from __future__ import annotations

from gi.repository import Gio, GObject, Gtk

from gaphor import UML
from gaphor.core import gettext
from gaphor.core.eventmanager import EventManager
from gaphor.core.format import format, parse
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    help_link,
    new_resource_builder,
    unsubscribe_all_on_destroy,
)
from gaphor.diagram.propertypages import (
    new_builder as diagram_new_builder,
)
from gaphor.transaction import Transaction
from gaphor.UML.actions.activity import ActivityParameterNodeItem
from gaphor.UML.actions.objectnode import ObjectNodeItem
from gaphor.UML.propertypages import (
    ShowTypedElementPropertyPage,
    TypedElementPropertyPage,
    create_list_store,
    list_item_factory,
    list_view_activated,
    list_view_key_handler,
    text_field_handlers,
    update_list_store,
)

new_builder = new_resource_builder("gaphor.UML.actions")


class ActivityParameterNodeView(GObject.Object):
    def __init__(
        self,
        node: UML.ActivityParameterNode | None,
        activity: UML.Activity,
        event_manager: EventManager,
    ):
        super().__init__()
        self.node = node
        self.activity = activity
        self.event_manager = event_manager

    editing = GObject.Property(type=bool, default=False)

    @GObject.Property(type=str)
    def parameter(self) -> str:
        return (format(self.node.parameter) or " ") if self.node else ""

    @parameter.setter  # type: ignore[no-redef]
    def parameter(self, value):
        with Transaction(self.event_manager):
            if not self.node:
                if not value:
                    return

                model = self.activity.model
                node = model.create(UML.ActivityParameterNode)
                node.parameter = model.create(UML.Parameter)
                node.parameter.behavior = self.activity
                self.node = node
                self.activity.node = node
            parse(self.node.parameter, value)

    def empty(self):
        return not self.node

    def unlink(self):
        if self.node:
            with Transaction(self.event_manager):
                self.node.unlink()

    def swap(self, item1, item2):
        return self.activity.node.swap(item1.node, item2.node)


def activity_parameter_node_model(
    activity: UML.Activity, event_manager: EventManager
) -> Gio.ListModel:
    return create_list_store(
        ActivityParameterNodeView,
        (
            node
            for node in activity.node
            if isinstance(node, UML.ActivityParameterNode) and node.parameter
        ),
        lambda node: ActivityParameterNodeView(node, activity, event_manager),
    )


def update_activity_parameter_node_model(
    store: Gio.ListStore, activity: UML.Activity, event_manager: EventManager
) -> Gio.ListStore:
    return update_list_store(
        store,
        lambda item: item.node,
        (
            node
            for node in activity.node
            if isinstance(node, UML.ActivityParameterNode) and node.parameter
        ),
        lambda node: ActivityParameterNodeView(node, activity, event_manager),
    )


@PropertyPages.register(UML.Activity)
class ActivityPage(PropertyPageBase):
    order = 40

    def __init__(self, subject: UML.Activity, event_manager: EventManager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        parameters = activity_parameter_node_model(self.subject, self.event_manager)

        builder = new_builder(
            "activity-editor",
            signals={
                "parameter-activated": (list_view_activated,),
                "parameter-key-pressed": (list_view_key_handler,),
            },
            binding={"parameters": parameters},
        )
        help_link(builder, "parameters-info-icon", "parameters-info")

        column_view: Gtk.ListView = builder.get_object("parameter-list")

        for column, factory in zip(
            column_view.get_columns(),
            [
                list_item_factory(
                    "text-field-cell.ui",
                    klass=ActivityParameterNodeView,
                    attribute=ActivityParameterNodeView.parameter,
                    placeholder_text=gettext("New Parameter…"),
                    signal_handlers=text_field_handlers("parameter"),
                ),
            ],
            strict=False,
        ):
            column.set_factory(factory)

        def on_nodes_changed(event):
            update_activity_parameter_node_model(
                parameters, self.subject, self.event_manager
            )

        watcher = self.subject.watcher()
        watcher.watch("node", on_nodes_changed)

        return unsubscribe_all_on_destroy(
            builder.get_object("activity-editor"), watcher
        )


class ActivityParameterNodeNamePropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("parameter.name", lambda *_: self.notify("name"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def name(self) -> str:
        return self.subject.parameter.name or ""

    @name.setter  # type: ignore[no-redef]
    def name(self, name: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.parameter.name = name


@PropertyPages.register(UML.ActivityParameterNode)
class ActivityParameterNodeNamePropertyPage(PropertyPageBase):
    """An adapter which works for any named item view.

    It also sets up a table view which can be extended.
    """

    order = 10

    def __init__(self, subject: UML.ActivityParameterNode, event_manager: EventManager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        builder = diagram_new_builder(
            "name-editor",
            binding=ActivityParameterNodeNamePropertyBinding(
                self.subject, self.event_manager
            ),
        )
        return builder.get_object("name-editor")


PropertyPages.register(UML.ObjectNode)(TypedElementPropertyPage)
PropertyPages.register(ObjectNodeItem)(ShowTypedElementPropertyPage)


@PropertyPages.register(UML.ActivityParameterNode)
class ActivityParameterNodeTypePropertyPage(TypedElementPropertyPage):
    @property
    def typed_element(self):
        return self.subject.parameter


@PropertyPages.register(ActivityParameterNodeItem)
class ShowActivityParameterNodeTypePropertyPage(ShowTypedElementPropertyPage):
    @property
    def typed_element(self):
        return self.item.subject.parameter


class ActivityParameterNodeDirectionPropertyBinding(GObject.Object):
    DIRECTION = list(UML.Parameter.direction.type)

    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("parameter.direction", lambda *_: self.notify("direction"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def direction(self) -> int:
        return self.DIRECTION.index(self.subject.parameter.direction)

    @direction.setter  # type: ignore[no-redef]
    def direction(self, selected: int):
        if 0 <= selected < len(self.DIRECTION):
            with Transaction(self.event_manager, context="editing"):
                self.subject.parameter.direction = self.DIRECTION[selected]


@PropertyPages.register(UML.ActivityParameterNode)
class ActivityParameterNodeDirectionPropertyPage(PropertyPageBase):
    order = 40

    def __init__(self, subject: UML.ActivityParameterNode, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not (self.subject and self.subject.parameter):
            return

        builder = new_builder(
            "parameter-direction-editor",
            binding=ActivityParameterNodeDirectionPropertyBinding(
                self.subject, self.event_manager
            ),
        )

        return builder.get_object("parameter-direction-editor")


class ShowActivityParameterNodeDirectionPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("show_direction", lambda *_: self.notify("show-direction"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_direction(self) -> bool:
        return self.item.show_direction

    @show_direction.setter  # type: ignore[no-redef]
    def show_direction(self, show_direction: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_direction = show_direction


@PropertyPages.register(ActivityParameterNodeItem)
class ShowActivityParameterNodeDirectionPropertyPage(PropertyPageBase):
    order = 40

    def __init__(self, item: ActivityParameterNodeItem, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not (self.item.subject and self.item.subject.parameter):
            return

        builder = new_builder(
            "show-parameter-direction-editor",
            binding=ShowActivityParameterNodeDirectionPropertyBinding(
                self.item, self.event_manager
            ),
        )

        return builder.get_object("show-parameter-direction-editor")
