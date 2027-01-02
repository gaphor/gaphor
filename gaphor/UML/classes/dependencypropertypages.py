from gi.repository import GObject

from gaphor import UML
from gaphor.core.modeling import swap_element_type
from gaphor.diagram.propertypages import PropertyPageBase, PropertyPages
from gaphor.transaction import Transaction
from gaphor.UML.classes.classespropertypages import new_builder
from gaphor.UML.classes.dependency import DependencyItem


class DependencyPropertyBinding(GObject.Object):
    def __init__(self, subject):
        super().__init__()
        self.subject = subject

    @GObject.Property(type=str)
    def head_type(self):
        source = self.subject.source[0]
        if source and isinstance(source, UML.NamedElement):
            return ".".join(source.qualifiedName)
        return ""

    @GObject.Property(type=str)
    def tail_type(self):
        target = self.subject.target[0]
        if target and isinstance(target, UML.NamedElement):
            return ".".join(target.qualifiedName)
        return ""


@PropertyPages.register(UML.Dependency)
class DependencyPropertyPage(PropertyPageBase):
    """Dependency editor."""

    order = 30

    def __init__(self, subject: UML.Dependency):
        self.subject = subject

    def construct(self):
        builder = new_builder(
            "dependency-editor",
            "dependency-size-group",
            binding=DependencyPropertyBinding(self.subject),
        )

        return builder.get_object("dependency-editor")


class DependencyItemPropertyBinding(GObject.Object):
    DEPENDENCIES = (
        UML.Dependency,
        UML.Usage,
        UML.Realization,
        UML.InterfaceRealization,
    )

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = self.item.watcher()
        self.watcher.watch("subject", lambda *_: self.notify("dependency-type"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def automatic(self):
        return self.item.auto_dependency

    @automatic.setter  # type: ignore[no-redef]
    def automatic(self, automatic: bool):
        with Transaction(self.event_manager):
            self.item.auto_dependency = automatic

    @GObject.Property(type=int)
    def dependency_type(self):
        return self.DEPENDENCIES.index(self.item.dependency_type)

    @dependency_type.setter  # type: ignore[no-redef]
    def dependency_type(self, selected):
        cls = self.DEPENDENCIES[selected]
        subject = self.item.subject

        if subject and type(subject) is not cls:
            with Transaction(self.event_manager):
                self.item.dependency_type = cls
                swap_element_type(subject, cls)
                self.item.request_update()


@PropertyPages.register(DependencyItem)
class DependencyItemPropertyPage(PropertyPageBase):
    """Dependency item editor."""

    order = 20

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "dependency-item-editor",
            binding=DependencyItemPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("dependency-item-editor")
