from gi.repository import GObject

from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_builder,
)
from gaphor.transaction import Transaction
from gaphor.UML import Comment


class CommentPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("body", lambda *_: self.notify("body"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def body(self) -> str:
        return self.subject.body or ""

    @body.setter  # type: ignore[no-redef]
    def body(self, body: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.body = body


@PropertyPages.register(Comment)
class CommentPropertyPage(PropertyPageBase):
    """Property page for Comments."""

    order = 10

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        subject = self.subject

        if not subject:
            return

        builder = new_builder(
            "comment-editor",
            binding=CommentPropertyBinding(subject, self.event_manager),
        )

        return builder.get_object("comment-editor")
