from gi.repository import GObject

from gaphor.C4Model import c4model
from gaphor.core import Transaction
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)

new_builder = new_resource_builder("gaphor.C4Model")


class DescriptionPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("description", lambda *_: self.notify("description"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def description(self) -> str:
        return self.subject.description or ""

    @description.setter  # type: ignore[no-redef]
    def description(self, description: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.description = description


@PropertyPages.register(c4model.Container)
@PropertyPages.register(c4model.Person)
class DescriptionPropertyPage(PropertyPageBase):
    order = 14

    def __init__(self, subject: c4model.Container | c4model.Person, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "description-editor",
            binding=DescriptionPropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("description-editor")


class TechnologyPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("technology", lambda *_: self.notify("technology"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def technology(self) -> str:
        return self.subject.technology or ""

    @technology.setter  # type: ignore[no-redef]
    def technology(self, technology: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.technology = technology


@PropertyPages.register(c4model.Container)
@PropertyPages.register(c4model.Dependency)
class TechnologyPropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, subject: c4model.Container | c4model.Dependency, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "technology-editor",
            binding=TechnologyPropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("technology-editor")
