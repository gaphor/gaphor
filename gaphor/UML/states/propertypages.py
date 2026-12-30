"""State items property pages.

To register property pages implemented in this module, it is imported in
gaphor.adapter package.
"""

from __future__ import annotations

from gi.repository import Gio, GObject

from gaphor import UML
from gaphor.diagram.propertypages import (
    LabelValue,
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)
from gaphor.transaction import Transaction
from gaphor.UML.states.state import StateItem
from gaphor.UML.states.statemachine import StateMachineItem

new_builder = new_resource_builder("gaphor.UML.states")


class TransitionPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("trigger[Behavior].name", lambda *_: self.notify("trigger"))
        self.watcher.watch(
            "guard[Constraint].specification[LiteralString].value",
            lambda *_: self.notify("guard"),
        )
        self.watcher.watch("action", lambda *_: self.notify("action"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def trigger(self) -> str:
        if self.subject.trigger:
            return self.subject.trigger.name or ""

        return ""

    @trigger.setter  # type: ignore[no-redef]
    def trigger(self, trigger: str):
        with Transaction(self.event_manager, context="editing"):
            if not self.subject.trigger:
                self.subject.trigger = self.subject.model.create(UML.Behavior)
            self.subject.trigger.name = trigger

    @GObject.Property(type=str)
    def guard(self) -> str:
        if self.subject.guard and isinstance(
            self.subject.guard.specification, UML.LiteralSpecification
        ):
            return str(self.subject.guard.specification.value) or ""

        return ""

    @guard.setter  # type: ignore[no-redef]
    def guard(self, guard: str):
        with Transaction(self.event_manager, context="editing"):
            if not self.subject.guard:
                self.subject.guard = self.subject.model.create(UML.Constraint)
            specification = self.subject.model.create(UML.LiteralString)
            specification.value = guard
            specification.owningConstraint = self.subject.guard
            self.subject.guard.specification = specification

    @GObject.Property(type=str)
    def action(self) -> str:
        if self.subject.action:
            return self.subject.action.name or ""

        return ""

    @action.setter  # type: ignore[no-redef]
    def action(self, action: str):
        with Transaction(self.event_manager, context="editing"):
            if not self.subject.action:
                self.subject.action = self.subject.model.create(UML.Behavior)
            self.subject.action.name = action


@PropertyPages.register(UML.Transition)
class TransitionPropertyPage(PropertyPageBase):
    """Transition property page allows to edit trigger, guard, and action specification."""

    order = 15

    subject: UML.Transition

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        builder = new_builder(
            "transition-editor",
            binding=TransitionPropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("transition-editor")


class StatePropertyBinding(GObject.Object):
    def __init__(self, subject, behavior_options, event_manager):
        super().__init__()
        self.subject = subject
        self.behavior_options = behavior_options
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("entry", lambda *_: self.notify("entry"))
        self.watcher.watch("exit", lambda *_: self.notify("exit"))
        self.watcher.watch("doActivity", lambda *_: self.notify("do-activity"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    def behavior_options_index(self, behavior):
        if behavior:
            return next(
                n
                for n, lv in enumerate(self.behavior_options)
                if lv.value == behavior.id
            )
        return 0

    def behavior_options_get(self, index):
        if id := self.behavior_options[index].value:
            element = self.subject.model.lookup(id)
            assert isinstance(element, UML.Behavior)
            return element
        return None

    @GObject.Property(type=int)
    def entry(self) -> int:
        return self.behavior_options_index(self.subject.entry)

    @entry.setter  # type: ignore[no-redef]
    def entry(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if element := self.behavior_options_get(selected):
                self.subject.entry = element
            else:
                del self.subject.entry

    @GObject.Property(type=int)
    def exit(self) -> int:
        return self.behavior_options_index(self.subject.exit)

    @exit.setter  # type: ignore[no-redef]
    def exit(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if element := self.behavior_options_get(selected):
                self.subject.exit = element
            else:
                del self.subject.exit

    @GObject.Property(type=int)
    def do_activity(self) -> int:
        return self.behavior_options_index(self.subject.doActivity)

    @do_activity.setter  # type: ignore[no-redef]
    def do_activity(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            if element := self.behavior_options_get(selected):
                self.subject.doActivity = element
            else:
                del self.subject.doActivity


@PropertyPages.register(UML.State)
class StatePropertyPage(PropertyPageBase):
    """State property page."""

    order = 15
    subject: UML.State

    def __init__(self, subject, event_manager):
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        options = self._behavior_options()

        builder = new_builder(
            "state-editor",
            binding={
                "binding": StatePropertyBinding(
                    self.subject, options, self.event_manager
                ),
                "state-behaviors": options,
            },
        )

        return builder.get_object("state-editor")

    def _behavior_options(self):
        options = Gio.ListStore.new(LabelValue)
        options.append(LabelValue("", None))

        for c in sorted(
            (c for c in self.subject.model.select(UML.Behavior) if c.name),
            key=lambda c: c.name or "",
        ):
            options.append(LabelValue(c.name, c.id))
        return options


class RegionPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch(
            "subject[State].region", lambda *_: self.notify("num-regions")
        )
        self.watcher.watch(
            "subject[StateMachine].region", lambda *_: self.notify("num-regions")
        )
        self.watcher.watch("show_regions", lambda *_: self.notify("show-regions"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def num_regions(self) -> int:
        return len(self.item.subject.region)

    @num_regions.setter  # type: ignore[no-redef]
    def num_regions(self, num_regions: int):
        with Transaction(self.event_manager, context="editing"):
            while num_regions > len(self.item.subject.region):
                region = self.item.subject.model.create(UML.Region)
                self.item.subject.region = region

            while num_regions < len(self.item.subject.region):
                region = self.item.subject.region[-1]
                region.unlink()

    @GObject.Property(type=bool, default=True)
    def show_regions(self) -> bool:
        return len(self.item.subject.region)

    @show_regions.setter  # type: ignore[no-redef]
    def show_regions(self, show_regions: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_regions = show_regions


@PropertyPages.register(StateItem)
@PropertyPages.register(StateMachineItem)
class RegionPropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, item: StateItem | StateMachineItem, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return

        builder = new_builder(
            "region-editor",
            binding=RegionPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("region-editor")
