from gi.repository import GObject

from gaphor.diagram.general.metadata import MetadataItem
from gaphor.diagram.general.simpleitem import Box, Diamond, Ellipse, Line, LineEndStyle
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_builder,
)
from gaphor.transaction import Transaction


class LabelPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("label", lambda *_: self.notify("label"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def label(self) -> str:
        return self.item.label or ""

    @label.setter  # type: ignore[no-redef]
    def label(self, label: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.label = label


@PropertyPages.register(Box)
@PropertyPages.register(Diamond)
@PropertyPages.register(Ellipse)
@PropertyPages.register(Line)
class LabelPropertyPage(PropertyPageBase):
    order = 10

    def __init__(self, item, event_manager):
        super().__init__()
        self.binding = LabelPropertyBinding(item, event_manager) if item else None

    def construct(self):
        if not self.binding:
            return

        builder = new_builder(
            "label-editor",
            binding=self.binding,
        )

        return builder.get_object("label-editor")

    def close(self):
        if self.binding:
            self.binding.run_dispose()


class LineEndPropertyBinding(GObject.Object):
    LINE_END_STYLES: tuple[LineEndStyle, ...] = (
        LineEndStyle.none,
        LineEndStyle.arrow,
        LineEndStyle.triangle,
        LineEndStyle.diamond,
    )

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("head_end", lambda *_: self.notify("head_end"))
        self.watcher.watch("tail_end", lambda *_: self.notify("tail_end"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def head_end(self) -> int:
        return self.LINE_END_STYLES.index(self.item.head_end)

    @head_end.setter  # type: ignore[no-redef]
    def head_end(self, selected: int):
        if 0 <= selected < len(self.LINE_END_STYLES):
            with Transaction(self.event_manager, context="editing"):
                self.item.head_end = self.LINE_END_STYLES[selected]

    @GObject.Property(type=int)
    def tail_end(self) -> int:
        return self.LINE_END_STYLES.index(self.item.tail_end)

    @tail_end.setter  # type: ignore[no-redef]
    def tail_end(self, selected: int):
        if 0 <= selected < len(self.LINE_END_STYLES):
            with Transaction(self.event_manager, context="editing"):
                self.item.tail_end = self.LINE_END_STYLES[selected]


@PropertyPages.register(Line)
class LineEndPropertyPage(PropertyPageBase):
    order = 11

    def __init__(self, item, event_manager):
        super().__init__()
        self.binding = LineEndPropertyBinding(item, event_manager) if item else None

    def construct(self):
        if not self.binding:
            return

        builder = new_builder(
            "line-end-editor",
            binding=self.binding,
        )

        return builder.get_object("line-end-editor")

    def close(self):
        if self.binding:
            self.binding.run_dispose()


class MetadataPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("createdBy", lambda *_: self.notify("created-by"))
        self.watcher.watch("description", lambda *_: self.notify("description"))
        self.watcher.watch("website", lambda *_: self.notify("website"))
        self.watcher.watch("revision", lambda *_: self.notify("revision"))
        self.watcher.watch("license", lambda *_: self.notify("license"))
        self.watcher.watch("createdOn", lambda *_: self.notify("created-on"))
        self.watcher.watch("updatedOn", lambda *_: self.notify("updated-on"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def created_by(self) -> str:
        return self.item.createdBy or ""

    @created_by.setter  # type: ignore[no-redef]
    def created_by(self, created_by: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.createdBy = created_by

    @GObject.Property(type=str)
    def description(self) -> str:
        return self.item.description or ""

    @description.setter  # type: ignore[no-redef]
    def description(self, description: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.description = description

    @GObject.Property(type=str)
    def website(self) -> str:
        return self.item.website or ""

    @website.setter  # type: ignore[no-redef]
    def website(self, website: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.website = website

    @GObject.Property(type=str)
    def revision(self) -> str:
        return self.item.revision or ""

    @revision.setter  # type: ignore[no-redef]
    def revision(self, revision: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.revision = revision

    @GObject.Property(type=str)
    def license(self) -> str:
        return self.item.license or ""

    @license.setter  # type: ignore[no-redef]
    def license(self, license: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.license = license

    @GObject.Property(type=str)
    def created_on(self) -> str:
        return self.item.createdOn or ""

    @created_on.setter  # type: ignore[no-redef]
    def created_on(self, created_on: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.createdOn = created_on

    @GObject.Property(type=str)
    def updated_on(self) -> str:
        return self.item.updatedOn or ""

    @updated_on.setter  # type: ignore[no-redef]
    def updated_on(self, updated_on: str):
        with Transaction(self.event_manager, context="editing"):
            self.item.updatedOn = updated_on


@PropertyPages.register(MetadataItem)
class MetadataPropertyPage(PropertyPageBase):
    def __init__(self, item, event_manager):
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "metadata-editor",
            binding=MetadataPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("metadata-editor")
