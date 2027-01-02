from __future__ import annotations

from gi.repository import GObject

from gaphor import UML
from gaphor.diagram.propertypages import (
    PropertyPageBase,
    PropertyPages,
    new_resource_builder,
)
from gaphor.SysML import sysml
from gaphor.SysML.blocks.block import BlockItem
from gaphor.SysML.blocks.interfaceblock import InterfaceBlockItem
from gaphor.SysML.blocks.property import PropertyItem
from gaphor.SysML.blocks.proxyport import ProxyPortItem
from gaphor.SysML.requirements import RequirementItem
from gaphor.transaction import Transaction
from gaphor.UML.classes.classespropertypages import (
    ATTRIBUTES_PAGE_CLASSIFIERS,
    OPERATIONS_PAGE_CLASSIFIERS,
    ShowOperationsPage,
)
from gaphor.UML.propertypages import (
    ShowTypedElementPropertyPage,
    TypedElementPropertyPage,
    list_of_classifiers,
)

new_builder = new_resource_builder("gaphor.SysML")


class RequirementPropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject and subject.watcher()
        self.watcher.watch("externalId", lambda *_: self.notify("external-id"))
        self.watcher.watch("text", lambda *_: self.notify("text"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def external_id(self) -> str:
        return self.subject.externalId or ""

    @external_id.setter  # type: ignore[no-redef]
    def external_id(self, external_id: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.externalId = external_id

    @GObject.Property(type=str)
    def text(self) -> str:
        return self.subject.text or ""

    @text.setter  # type: ignore[no-redef]
    def text(self, text: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.text = text


@PropertyPages.register(sysml.Requirement)
class RequirementPropertyPage(PropertyPageBase):
    order = 15

    def __init__(self, subject: sysml.Requirement, event_manager):
        super().__init__()
        assert subject
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()

    def construct(self):
        builder = new_builder(
            "requirement-editor",
            binding=RequirementPropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("requirement-editor")


class RequirementItemPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("show_text", lambda *_: self.notify("show-text"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_text(self) -> bool:
        return self.item.show_text

    @show_text.setter  # type: ignore[no-redef]
    def show_text(self, show_text: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_text = show_text


@PropertyPages.register(RequirementItem)
class RequirementItemPropertyPage(PropertyPageBase):
    order = 16

    def __init__(self, item: RequirementItem, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return

        builder = new_builder(
            "requirement-item-editor",
            binding=RequirementItemPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("requirement-item-editor")


ATTRIBUTES_PAGE_CLASSIFIERS.extend([sysml.ValueType])
OPERATIONS_PAGE_CLASSIFIERS.extend([sysml.Block, sysml.InterfaceBlock, sysml.ValueType])
PropertyPages.register(BlockItem)(ShowOperationsPage)
PropertyPages.register(InterfaceBlockItem)(ShowOperationsPage)

PropertyPages.register(UML.Property)(TypedElementPropertyPage)
PropertyPages.register(PropertyItem)(ShowTypedElementPropertyPage)
PropertyPages.register(sysml.ProxyPort)(TypedElementPropertyPage)
PropertyPages.register(ProxyPortItem)(ShowTypedElementPropertyPage)


class CompartmentPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("show_parts", lambda *_: self.notify("show-parts"))
        self.watcher.watch("show_references", lambda *_: self.notify("show-references"))
        self.watcher.watch("show_values", lambda *_: self.notify("show-values"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_parts(self) -> bool:
        return self.item.show_parts

    @show_parts.setter  # type: ignore[no-redef]
    def show_parts(self, show_parts: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_parts = show_parts

    @GObject.Property(type=bool, default=False)
    def show_references(self) -> bool:
        return self.item.show_references

    @show_references.setter  # type: ignore[no-redef]
    def show_references(self, show_references: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_references = show_references

    @GObject.Property(type=bool, default=False)
    def show_values(self) -> bool:
        return self.item.show_values

    @show_values.setter  # type: ignore[no-redef]
    def show_values(self, show_values: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_values = show_values


@PropertyPages.register(BlockItem)
class CompartmentPage(PropertyPageBase):
    """An editor for Block items."""

    order = 30

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return

        builder = new_builder(
            "compartment-editor",
            binding=CompartmentPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("compartment-editor")


class InterfaceBlockPropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("show_values", lambda *_: self.notify("show-values"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def show_values(self) -> bool:
        return self.item.show_values

    @show_values.setter  # type: ignore[no-redef]
    def show_values(self, show_values: bool):
        with Transaction(self.event_manager, context="editing"):
            self.item.show_values = show_values


@PropertyPages.register(InterfaceBlockItem)
class InterfaceBlockPage(PropertyPageBase):
    """An editor for InterfaceBlock items."""

    order = 30

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        if not self.item.subject:
            return

        builder = new_builder(
            "interfaceblock-editor",
            binding=InterfaceBlockPropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("interfaceblock-editor")


class PropertyAggregationBinding(GObject.Object):
    AGGREGATION = ("none", "shared", "composite")

    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("aggregation", lambda *_: self.notify("aggregation"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=int)
    def aggregation(self) -> int:
        return self.AGGREGATION.index(self.subject.aggregation)

    @aggregation.setter  # type: ignore[no-redef]
    def aggregation(self, selected: int):
        with Transaction(self.event_manager, context="editing"):
            self.subject.aggregation = self.AGGREGATION[selected]


@PropertyPages.register(UML.Property)
class PropertyAggregationPropertyPage(PropertyPageBase):
    """An editor for Properties (a.k.a.

    attributes).
    """

    order = 30

    def __init__(self, subject: UML.Property, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject or isinstance(self.subject, UML.Port):
            return

        builder = new_builder(
            "property-aggregation-editor",
            binding=PropertyAggregationBinding(self.subject, self.event_manager),
        )

        return builder.get_object("property-aggregation-editor")


class ItemFlowPropertyBinding(GObject.Object):
    def __init__(self, subject, classifiers, event_manager):
        super().__init__()
        self.subject = subject
        self.classifiers = classifiers
        self.event_manager = event_manager
        self.watcher = subject.watcher()

        if isinstance(subject, UML.Connector):
            self.watcher.watch(
                "informationFlow[SysML:ItemFlow].itemProperty.name",
                lambda *_: self.notify("item-flow-name"),
            )
            self.watcher.watch(
                "informationFlow[SysML:ItemFlow].itemProperty.type.name",
                lambda *_: self.notify("item-flow-type"),
            )
        elif isinstance(subject, UML.Relationship):
            self.watcher.watch(
                "abstraction[SysML:ItemFlow].itemProperty.name",
                lambda *_: self.notify("item-flow-name"),
            )
            self.watcher.watch(
                "abstraction[SysML:ItemFlow].itemProperty.type.name",
                lambda *_: self.notify("item-flow-type"),
            )

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def use_item_flow(self) -> bool:
        return isinstance(item_flow(self.subject), sysml.ItemFlow)

    @use_item_flow.setter  # type: ignore[no-redef]
    def use_item_flow(self, active: bool):
        subject = self.subject
        iflow = item_flow(self.subject)
        with Transaction(self.event_manager, context="editing"):
            if active and not iflow:
                if isinstance(subject, UML.Connector):
                    subject.informationFlow = create_item_flow(subject)
                elif isinstance(subject, UML.Association):
                    subject.abstraction = create_item_flow(subject)
            elif not active and iflow:
                iflow.unlink()

    @GObject.Property(type=str)
    def item_flow_name(self):
        if (iflow := item_flow(self.subject)) and iflow.itemProperty:
            return iflow.itemProperty.name or ""
        return ""

    @item_flow_name.setter  # type: ignore[no-redef]
    def item_flow_name(self, name: str):
        if not (iflow := item_flow(self.subject)):
            return

        with Transaction(self.event_manager, context="editing"):
            iflow.itemProperty.name = name

    @GObject.Property(type=int)
    def item_flow_type(self):
        if not (iflow := item_flow(self.subject)):
            return 0

        next(
            n
            for n, lv in enumerate(self.classifiers)
            if lv.value == iflow.itemProperty.type.id
        )

    @item_flow_type.setter  # type: ignore[no-redef]
    def item_flow_type(self, selected: int):
        if not (iflow := item_flow(self.subject)):
            return

        with Transaction(self.event_manager):
            if id := self.classifiers[selected].value:
                element = self.subject.model.lookup(id)
                assert isinstance(element, UML.Type)
                iflow.itemProperty.type = element
            else:
                del iflow.itemProperty.type


@PropertyPages.register(UML.Association)
@PropertyPages.register(UML.Connector)
class ItemFlowPropertyPage(PropertyPageBase):
    """Item Flow on Connectors."""

    order = 35

    def __init__(self, subject: UML.Association | UML.Connector, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        classifiers = list_of_classifiers(self.subject.model, UML.Classifier)

        builder = new_builder(
            "item-flow-editor",
            signals={
                "invert-direction-changed": (self.on_invert_direction_changed,),
            },
            binding={
                "binding": ItemFlowPropertyBinding(
                    self.subject, classifiers, self.event_manager
                ),
                "classifiers": classifiers,
            },
        )

        return builder.get_object("item-flow-editor")

    def on_invert_direction_changed(self, button):
        if not (iflow := item_flow(self.subject)):
            return

        with Transaction(self.event_manager):
            iflow.informationSource, iflow.informationTarget = (
                iflow.informationTarget,
                iflow.informationSource,
            )


def item_flow(subject: UML.Connector | UML.Relationship) -> sysml.ItemFlow | None:
    if isinstance(subject, UML.Connector):
        iflows = subject.informationFlow
    elif isinstance(subject, UML.Relationship):
        iflows = subject.abstraction

    return next((f for f in iflows if isinstance(f, sysml.ItemFlow)), None)


def create_item_flow(subject: UML.Association | UML.Connector) -> sysml.ItemFlow:
    iflow = subject.model.create(sysml.ItemFlow)
    if isinstance(subject, UML.Connector):
        iflow.informationSource = subject.end[0].role
        iflow.informationTarget = subject.end[1].role
    elif isinstance(subject, UML.Association):
        iflow.informationSource = subject.memberEnd[0]
        iflow.informationTarget = subject.memberEnd[1]
    iflow.itemProperty = subject.model.create(UML.Property)
    return iflow
