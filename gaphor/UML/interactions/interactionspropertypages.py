from gi.repository import GObject

from gaphor import UML
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)
from gaphor.transaction import Transaction
from gaphor.UML.interactions.interactionsconnect import get_lifeline
from gaphor.UML.interactions.message import MessageItem
from gaphor.UML.propertypages import list_of_classifiers

new_builder = new_resource_builder("gaphor.UML.interactions")


class LifelinePropertyBinding(GObject.Object):
    def __init__(self, subject, classifiers, event_manager):
        super().__init__()
        self.subject = subject
        self.classifiers = classifiers
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("represents", lambda *_: self.notify("represents"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int, default=False)
    def represents(self) -> int:
        if self.subject.represents:
            return next(
                n
                for n, lv in enumerate(self.classifiers)
                if lv.value == self.subject.represents.id
            )
        return 0

    @represents.setter  # type: ignore[no-redef]
    def represents(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if id := self.classifiers[selected].value:
                element = self.subject.model.lookup(id)
                assert isinstance(element, UML.ConnectableElement)
                self.subject.represents = element
            else:
                del self.subject.represents


@PropertyPages.register(UML.Lifeline)
class LifelinePropertyPage(PropertyPageBase):
    order = 31

    def __init__(self, subject: UML.Lifeline, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        classifiers = list_of_classifiers(self.subject.model, UML.ConnectableElement)

        builder = new_builder(
            "lifeline-editor",
            binding={
                "binding": LifelinePropertyBinding(
                    self.subject, classifiers, self.event_manager
                ),
                "classifiers": classifiers,
            },
        )

        return builder.get_object("lifeline-editor")


class MessagePropertyBinding(GObject.Object):
    MESSAGE_SORT = (
        "synchCall",
        "asynchCall",
        "asynchSignal",
        "reply",
        "createMessage",
        "deleteMessage",
    )

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch(
            "subject[Message].messageSort", lambda *_: self.notify("message_sort")
        )

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def message_sort(self) -> int:
        return self.MESSAGE_SORT.index(self.item.subject.messageSort)

    @message_sort.setter  # type: ignore[no-redef]
    def message_sort(self, selected: int):
        ms = self.MESSAGE_SORT[selected]

        item = self.item
        subject = item.subject
        lifeline = get_lifeline(item, item.tail)

        with Transaction(self.event_manager):
            # allow only one delete message to connect to lifeline's lifetime
            # destroyed status can be changed only by delete message itself
            if lifeline and (
                subject.messageSort == "deleteMessage" or not lifeline.is_destroyed
            ):
                is_destroyed = ms == "deleteMessage"
                lifeline.is_destroyed = is_destroyed
                lifeline.request_update()

            subject.messageSort = ms
            item.request_update()


@PropertyPages.register(MessageItem)
class MessagePropertyPage(PropertyPageBase):
    """Property page for editing message items.

    When message is on communication diagram, then additional messages
    can be added. On sequence diagram sort of message can be changed.
    """

    order = 15

    def __init__(self, item, event_manager):
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        item = self.item
        subject = item.subject

        if not subject or item.is_communication():
            return

        builder = new_builder(
            "message-editor",
            binding=MessagePropertyBinding(self.item, self.event_manager),
        )

        # disallow connecting two delete messages to a lifeline
        lifeline = get_lifeline(item, item.tail)
        dropdown = builder.get_object("message-combo")

        if (
            lifeline
            and lifeline.is_destroyed
            and subject.messageSort != "deleteMessage"
        ):
            dropdown.get_model().remove(
                MessagePropertyBinding.MESSAGE_SORT.index("deleteMessage")
            )

        return builder.get_object("message-editor")
