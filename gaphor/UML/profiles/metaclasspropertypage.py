from gi.repository import GObject, Gtk

from gaphor import UML
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)
from gaphor.transaction import Transaction

new_builder = new_resource_builder("gaphor.UML.profiles")


def _issubclass(c, b):
    try:
        return issubclass(c, b)
    except TypeError:
        return False


class MetaclassPropertyBinding(GObject.Object):
    CLASSES = sorted(
        c
        for c in dir(UML)
        if _issubclass(getattr(UML, c), UML.Element) and c != "Stereotype"
    )

    def __init__(self, subject: UML.Class, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("name", lambda *_: self.notify("name"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def name(self) -> int:
        if self.subject.name in self.CLASSES:
            return self.CLASSES.index(self.subject.name)
        return 0

    @name.setter  # type: ignore[no-redef]
    def name(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            self.subject.name = self.CLASSES[selected]


@PropertyPages.register(UML.Class)
class MetaclassPropertyPage(PropertyPageBase):
    """Adapter which shows a property page for a class view.

    Also handles metaclasses.
    """

    order = 10

    subject: UML.Class

    def __init__(self, subject: UML.Class, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not UML.recipes.is_metaclass(self.subject):
            return

        builder = new_builder(
            "metaclass-editor",
            binding={
                "binding": MetaclassPropertyBinding(self.subject, self.event_manager),
                "classes": Gtk.StringList.new(MetaclassPropertyBinding.CLASSES),
            },
        )

        return builder.get_object("metaclass-editor")
