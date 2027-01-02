import math

from gi.repository import GObject

from gaphor import UML
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)
from gaphor.transaction import Transaction
from gaphor.UML import recipes
from gaphor.UML.actions.activitynodes import DecisionNodeItem, ForkNodeItem
from gaphor.UML.actions.objectnode import ObjectNodeItem
from gaphor.UML.propertypages import list_of_classifiers

new_builder = new_resource_builder("gaphor.UML.actions")


class ObjectNodePropertyBinding(GObject.Object):
    ORDERING_VALUES = ["unordered", "ordered", "LIFO", "FIFO"]

    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("upperBound", lambda *_: self.notify("upper-bound"))
        self.watcher.watch("ordering", lambda *_: self.notify("ordering"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def upper_bound(self) -> str:
        if self.subject.upperBound:
            text = UML.recipes.get_literal_value_as_string(self.subject.upperBound)
            if isinstance(text, str):
                return text
        return ""

    @upper_bound.setter  # type: ignore[no-redef]
    def upper_bound(self, value: str):
        value = value.strip()
        with Transaction(self.event_manager, context="editing"):
            if value == "":
                self.subject.upperBound = None
            else:
                upperBound = self.subject.model.create(UML.LiteralString)
                upperBound.value = value
                upperBound.objectNode = self.subject
                self.subject.upperBound = upperBound

    @GObject.Property(type=int)
    def ordering(self) -> int:
        return self.ORDERING_VALUES.index(self.subject.ordering)

    @ordering.setter  # type: ignore[no-redef]
    def ordering(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            self.subject.ordering = self.ORDERING_VALUES[selected]


@PropertyPages.register(UML.ObjectNode)
class ObjectNodePropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, subject: UML.ObjectNode, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        subject = self.subject

        if not subject or isinstance(subject, (UML.ActivityParameterNode, UML.Pin)):
            return

        builder = new_builder(
            "object-node-editor",
            binding=ObjectNodePropertyBinding(subject, self.event_manager),
        )

        return builder.get_object("object-node-editor")


class ShowObjectNodePropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("show_ordering", lambda *_: self.notify("show-ordering"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_ordering(self) -> bool:
        return self.item.show_ordering

    @show_ordering.setter  # type: ignore[no-redef]
    def show_ordering(self, show_ordering: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_ordering = show_ordering


@PropertyPages.register(ObjectNodeItem)
class ShowObjectNodePropertyPage(PropertyPageBase):
    order = 16

    def __init__(self, item: ObjectNodeItem, event_manager):
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return

        builder = new_builder(
            "show-object-node-editor",
            binding=ShowObjectNodePropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("show-object-node-editor")


class ValueSpecificationActionPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("value", lambda *_: self.notify("value"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def value(self) -> str:
        return self.subject.value or ""

    @value.setter  # type: ignore[no-redef]
    def value(self, value: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.value = value


@PropertyPages.register(UML.ValueSpecificationAction)
class ValueSpecificationActionPropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, item, event_manager):
        self.subject = item
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "value-specifiation-action-editor",
            binding=ValueSpecificationActionPropertyBinding(
                self.subject, self.event_manager
            ),
        )

        return builder.get_object("value-specifiation-action-editor")


class CallBehaviorActionPropertyBinding(GObject.Object):
    def __init__(self, subject, behaviors, event_manager):
        super().__init__()
        self.subject = subject
        self.behaviors = behaviors
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("behavior", lambda *_: self.notify("behavior"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def behavior(self) -> int:
        if not self.subject.behavior:
            return 0
        return next(
            n
            for n, lv in enumerate(self.behaviors)
            if lv.value == self.subject.behavior.id
        )

    @behavior.setter  # type: ignore[no-redef]
    def behavior(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if id := self.behaviors[selected].value:
                element = self.subject.model.lookup(id)
                assert isinstance(element, UML.Behavior)
                self.subject.behavior = element
            else:
                del self.subject.behavior


@PropertyPages.register(UML.CallBehaviorAction)
class CallBehaviorActionPropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, item, event_manager):
        self.subject = item
        self.event_manager = event_manager

    def construct(self):
        behaviors = list_of_classifiers(self.subject.model, UML.Behavior)

        builder = new_builder(
            "call-action-editor",
            binding={
                "binding": CallBehaviorActionPropertyBinding(
                    self.subject, behaviors, self.event_manager
                ),
                "behaviors": behaviors,
            },
        )

        return builder.get_object("call-action-editor")


class DecisionNodePropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch(
            "show_underlying_type", lambda *_: self.notify("show-underlying-type")
        )

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_underlying_type(self) -> bool:
        return self.item.show_underlying_type

    @show_underlying_type.setter  # type: ignore[no-redef]
    def show_underlying_type(self, show_underlying_type: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_underlying_type = show_underlying_type


@PropertyPages.register(DecisionNodeItem)
class DecisionNodePropertyPage(PropertyPageBase):
    order = 20

    def __init__(self, item, event_manager):
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "decision-node-editor",
            binding=DecisionNodePropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("decision-node-editor")


class ForkNodePropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    @GObject.Property(type=bool, default=False)
    def horizontal(self) -> bool:
        return self.item.matrix[2] != 0

    @horizontal.setter  # type: ignore[no-redef]
    def horizontal(self, active: bool):
        horizontal = self.horizontal
        with Transaction(self.event_manager):
            if active and not horizontal:
                self.item.matrix.rotate(math.pi / 2)
            elif not active and horizontal:
                self.item.matrix.rotate(-math.pi / 2)
            self.item.request_update()


@PropertyPages.register(ForkNodeItem)
class ForkNodePropertyPage(PropertyPageBase):
    order = 20

    def __init__(self, item, event_manager):
        self.binding = ForkNodePropertyBinding(item, event_manager)

    def construct(self):
        builder = new_builder("fork-node-editor", binding=self.binding)

        return builder.get_object("fork-node-editor")


class JoinNodePropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("joinSpec", lambda *_: self.notify("join-spec"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def join_spec(self) -> str:
        return UML.recipes.get_literal_value_as_string(self.subject.joinSpec) or ""

    @join_spec.setter  # type: ignore[no-redef]
    def join_spec(self, value: str):
        value = value.strip()
        with Transaction(self.event_manager, context="editing"):
            if self.subject.joinSpec is None:
                joinSpec = self.subject.model.create(UML.LiteralString)
                self.subject.joinSpec = joinSpec

            if UML.recipes.get_literal_value_as_string(self.subject.joinSpec) != value:
                self.subject.joinSpec.value = value


@PropertyPages.register(UML.JoinNode)
class JoinNodePropertyPage(PropertyPageBase):
    order = 15

    subject: UML.JoinNode

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        subject = self.subject

        if not subject:
            return

        builder = new_builder(
            "join-node-editor",
            binding=JoinNodePropertyBinding(subject, self.event_manager),
        )

        return builder.get_object("join-node-editor")


class FlowPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject and subject.watcher()
        self.watcher.watch("guard", lambda *_: self.notify("guard"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def guard(self) -> str:
        if self.subject.guard:
            return self.subject.guard.value or ""
        return ""

    @guard.setter  # type: ignore[no-redef]
    def guard(self, value: str):
        value = value.strip()
        with Transaction(self.event_manager, context="editing"):
            if self.subject.guard is None:
                guard = self.subject.model.create(UML.LiteralString)
                self.subject.guard = guard

            if UML.recipes.get_literal_value_as_string(self.subject.guard) != value:
                self.subject.guard.value = value


@PropertyPages.register(UML.ControlFlow)
@PropertyPages.register(UML.ObjectFlow)
class FlowPropertyPageAbstract(PropertyPageBase):
    """Flow item element editor."""

    order = 15

    subject: UML.ActivityEdge

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject and subject.watcher()

    def construct(self):
        subject = self.subject

        if not subject:
            return

        builder = new_builder(
            "transition-editor",
            binding=FlowPropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("transition-editor")


class PinPropertyBinding(GObject.Object):
    def __init__(self, subject, classifiers, event_manager):
        super().__init__()
        self.subject = subject
        self.classifiers = classifiers
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("type", lambda *_: self.notify("pin-type"))
        self.watcher.watch("lowerValue", lambda *_: self.notify("multiplicity-lower"))
        self.watcher.watch("upperValue", lambda *_: self.notify("multiplicity-upper"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def pin_type(self) -> int:
        if not self.subject.type:
            return 0
        return next(
            n
            for n, lv in enumerate(self.classifiers)
            if lv.value == self.subject.type.id
        )

    @pin_type.setter  # type: ignore[no-redef]
    def pin_type(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if id := self.classifiers[selected].value:
                element = self.subject.model.lookup(id)
                assert isinstance(element, UML.Type)
                self.subject.type = element
            else:
                del self.subject.type

    @GObject.Property(type=str)
    def multiplicity_lower(self) -> str:
        return recipes.get_multiplicity_lower_value_as_string(self.subject) or ""

    @multiplicity_lower.setter  # type: ignore[no-redef]
    def multiplicity_lower(self, value: str):
        with Transaction(self.event_manager, context="editing"):
            recipes.set_multiplicity_lower_value(self.subject, value.strip())

    @GObject.Property(type=str)
    def multiplicity_upper(self) -> str:
        return recipes.get_multiplicity_upper_value_as_string(self.subject) or ""

    @multiplicity_upper.setter  # type: ignore[no-redef]
    def multiplicity_upper(self, value: str):
        with Transaction(self.event_manager, context="editing"):
            recipes.set_multiplicity_upper_value(self.subject, value.strip())


@PropertyPages.register(UML.Pin)
class PinPropertyPage(PropertyPageBase):
    """Pin element editor."""

    order = 15

    subject: UML.Pin

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        subject = self.subject

        if not subject:
            return

        classifiers = list_of_classifiers(subject.model, UML.Classifier)

        builder = new_builder(
            "pin-editor",
            binding={
                "binding": PinPropertyBinding(subject, classifiers, self.event_manager),
                "classifiers": classifiers,
            },
        )

        return builder.get_object("pin-editor")
