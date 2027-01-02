from gi.repository import GObject

from gaphor import UML
from gaphor.core.format import format, parse
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    help_link,
)
from gaphor.i18n import gettext
from gaphor.transaction import Transaction
from gaphor.UML.classes.association import AssociationItem
from gaphor.UML.classes.classespropertypages import new_builder
from gaphor.UML.profiles.stereotypepropertypages import (
    stereotype_key_handler,
    stereotype_model,
    stereotype_set_model_with_interaction,
)


class AssociationEndBinding(GObject.Object):
    NAVIGABILITY = (None, False, True)
    AGGREGATION = list(UML.Property.aggregation.type)

    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self._navigability = subject.navigability
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("name", lambda *_: self.notify("name"))
        self.watcher.watch("name", lambda *_: self.notify("name"))
        self.watcher.watch("visibility", lambda *_: self.notify("name"))
        self.watcher.watch("lowerValue", lambda *_: self.notify("name"))
        self.watcher.watch("upperValue", lambda *_: self.notify("name"))
        self.watcher.watch("type", self.keep_navigability)

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    def keep_navigability(self, _event):
        self.update_navigability(self._navigability)

    @GObject.Property(type=str)
    def title(self) -> str:
        if self.subject.type:
            return gettext("Member End (: {name})").format(name=self.subject.type.name)
        return gettext("Member End")

    @GObject.Property(type=str)
    def name(self) -> str:
        return (
            format(
                self.subject,
                visibility=True,
                is_derived=True,
                multiplicity=True,
            )
            or ""
        )

    @name.setter  # type: ignore[no-redef]
    def name(self, name: str):
        with Transaction(self.event_manager, context="editing"):
            parse(self.subject, name)

    @GObject.Property(type=int)
    def navigability(self):
        return self.NAVIGABILITY.index(self.subject.navigability)

    @navigability.setter  # type: ignore[no-redef]
    def navigability(self, selected: int):
        self.update_navigability(self.NAVIGABILITY[selected])

    def update_navigability(self, navigability):
        if self.subject and self.subject.opposite and self.subject.opposite.type:
            with Transaction(self.event_manager):
                UML.recipes.set_navigability(
                    self.subject.association,
                    self.subject,
                    navigability,
                )
                self._navigability = self.subject.navigability

    @GObject.Property(type=int)
    def aggregation(self):
        return self.AGGREGATION.index(self.subject.aggregation)

    @aggregation.setter  # type: ignore[no-redef]
    def aggregation(self, selected: int):
        aggregation = self.AGGREGATION[selected]
        if aggregation != self.subject.aggregation:
            with Transaction(self.event_manager):
                self.subject.aggregation = aggregation


@PropertyPages.register(UML.Association)
class AssociationPropertyPage(PropertyPageBase):
    order = 20

    def __init__(self, subject: UML.Association, event_manager):
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject and subject.watcher()
        self.end_name_change_semaphore = 0

    def construct(self):
        if not self.subject or isinstance(self.subject, UML.Extension):
            return

        head_subject = self.subject.memberEnd[0]
        tail_subject = self.subject.memberEnd[1]

        builder = new_builder(
            "association-editor",
            signals={
                "head-stereotype-key-pressed": (stereotype_key_handler,),
                "tail-stereotype-key-pressed": (stereotype_key_handler,),
            },
            binding={
                "head": AssociationEndBinding(head_subject, self.event_manager),
                "tail": AssociationEndBinding(tail_subject, self.event_manager),
            },
        )

        help_link(builder, "head-info-icon", "head-info")
        help_link(builder, "tail-info-icon", "tail-info")

        self.construct_end(builder, "head", head_subject)
        self.construct_end(builder, "tail", tail_subject)

        return builder.get_object("association-editor")

    def construct_end(self, builder, end_name, subject):
        if stereotypes_model := stereotype_model(subject, self.event_manager):
            stereotype_list = builder.get_object(f"{end_name}-stereotype-list")
            stereotype_set_model_with_interaction(stereotype_list, stereotypes_model)
        else:
            stereotype_frame = builder.get_object(f"{end_name}-stereotype-frame")
            stereotype_frame.set_visible(False)


@PropertyPages.register(AssociationItem)
class AssociationDirectionPropertyPage(PropertyPageBase):
    order = 20

    def __init__(self, item: AssociationItem, event_manager):
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return None

        builder = new_builder(
            "association-direction-editor",
            signals={
                "show-direction-changed": (self._on_show_direction_change,),
                "invert-direction-changed": (self.on_invert_direction_change,),
            },
        )

        show_direction = builder.get_object("show-direction")
        show_direction.set_active(self.item.show_direction)

        return builder.get_object("association-direction-editor")

    def _on_show_direction_change(self, button, gparam):
        with Transaction(self.event_manager):
            self.item.show_direction = button.get_active()

    def on_invert_direction_change(self, button):
        with Transaction(self.event_manager):
            self.item.invert_direction()
