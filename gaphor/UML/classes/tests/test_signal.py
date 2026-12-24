"""Test signals."""

from gaphor import UML
from gaphor.core.format import format, parse
from gaphor.core.modeling import StyleSheet
from gaphor.core.modeling.diagram import StyledItem
from gaphor.diagram.drop import drop
from gaphor.diagram.tests.fixtures import connect
from gaphor.diagram.text import FontWeight
from gaphor.UML.classes.association import AssociationItem, draw_tail_navigable
from gaphor.UML.classes.classestoolbox import classes
from gaphor.UML.classes.generalization import GeneralizationItem
from gaphor.UML.classes.klass import ClassItem
from gaphor.UML.classes.signal import SignalItem
from gaphor.UML.toolbox import uml_element_types


def stereotype_text(item):
    return item.shape.children[0].child.children[0].child.text()


def compartments(item):
    return item.shape.children[1:]


def style_nodes(node):
    for child in node.children():
        yield child
        yield from style_nodes(child)


def test_signal_item_shows_signal_keyword(create):
    item = create(SignalItem, UML.Signal)

    assert stereotype_text(item) == "«signal»"


def test_signal_tool_creates_a_signal_in_the_diagram_package(diagram, element_factory):
    package = element_factory.create(UML.Package)
    diagram.element = package
    tool = next(tool for tool in classes.tools if tool.id == "toolbox-signal")

    item = tool.item_factory(diagram)

    assert isinstance(item, SignalItem)
    assert isinstance(item.subject, UML.Signal)
    assert item.subject.name
    assert item.subject.package is package


def test_signal_can_be_created_from_the_model_browser():
    assert UML.Signal in [info.element_type for info in uml_element_types]


def test_drop_signal_on_diagram(diagram, element_factory):
    signal = element_factory.create(UML.Signal)

    item = drop(signal, diagram, 0, 0)

    assert isinstance(item, SignalItem)
    assert item.subject is signal


def test_signal_item_name_is_bold(create, element_factory):
    style_sheet = element_factory.create(StyleSheet)
    item = create(SignalItem, UML.Signal)

    name = next(n for n in style_nodes(StyledItem(item)) if n.name() == "name")

    assert style_sheet.compute_style(name)["font-weight"] == FontWeight.BOLD


def test_signal_item_has_an_attributes_compartment(create, element_factory):
    item = create(SignalItem, UML.Signal)

    assert len(compartments(item)) == 1
    assert len(compartments(item)[0].child.children) == 0

    attr = element_factory.create(UML.Property)
    attr.name = "level"
    item.subject.ownedAttribute = attr

    assert len(compartments(item)) == 1
    assert len(compartments(item)[0].child.children) == 1


def test_signal_item_hide_attributes(create, element_factory):
    item = create(SignalItem, UML.Signal)
    item.subject.ownedAttribute = element_factory.create(UML.Property)

    item.show_attributes = False

    assert not compartments(item)


def test_signal_item_attribute_removal(create, element_factory):
    item = create(SignalItem, UML.Signal)
    attr = element_factory.create(UML.Property)
    item.subject.ownedAttribute = attr
    item.subject.ownedAttribute = element_factory.create(UML.Property)

    attr.unlink()

    assert len(compartments(item)[0].child.children) == 1


def test_signal_item_resizes_for_attribute(create, diagram, element_factory):
    item = create(SignalItem, UML.Signal)
    attr = element_factory.create(UML.Property)
    attr.name = "level"
    item.subject.ownedAttribute = attr
    diagram.update({item})
    width = item.width

    attr.name = "x" * 25
    diagram.update({item})

    assert item.width > width


def test_signal_item_persistence(create, element_factory, saver, loader):
    item = create(SignalItem, UML.Signal)
    item.subject.name = "Alarm"
    attr = element_factory.create(UML.Property)
    parse(attr, "+ level: int")
    item.subject.ownedAttribute = attr
    item.show_attributes = False

    loader(saver())

    (new_item,) = element_factory.select(SignalItem)
    (new_signal,) = element_factory.select(UML.Signal)
    assert new_item.subject is new_signal
    assert not new_item.show_attributes
    assert new_signal.name == "Alarm"
    assert format(new_signal.ownedAttribute[0]) == "+ level: int"
    assert new_signal.ownedAttribute[0].owningSignal is new_signal


def test_generalization_between_signals(create):
    general = create(SignalItem, UML.Signal)
    specific = create(SignalItem, UML.Signal)
    generalization = create(GeneralizationItem)

    connect(generalization, generalization.head, specific)
    connect(generalization, generalization.tail, general)

    assert generalization.subject.general is general.subject
    assert generalization.subject.specific is specific.subject


def test_navigable_association_from_class_to_signal(create):
    klass = create(ClassItem, UML.Class)
    signal = create(SignalItem, UML.Signal)
    association = create(AssociationItem)
    connect(association, association.head, klass)
    connect(association, association.tail, signal)

    UML.recipes.set_navigability(association.subject, association.tail_subject, True)

    assert association.tail_subject.type is signal.subject
    assert association.tail_subject in klass.subject.ownedAttribute
    assert association.tail_subject.navigability is True
    assert association.draw_tail is draw_tail_navigable


def test_navigable_association_from_signal_to_class(create):
    signal = create(SignalItem, UML.Signal)
    klass = create(ClassItem, UML.Class)
    association = create(AssociationItem)
    connect(association, association.head, signal)
    connect(association, association.tail, klass)

    UML.recipes.set_navigability(association.subject, association.tail_subject, True)

    assert association.tail_subject.type is klass.subject
    assert association.tail_subject in signal.subject.ownedAttribute
    assert association.tail_subject.navigability is True
    assert association.draw_tail is draw_tail_navigable


def test_association_end_is_not_shown_as_signal_attribute(create):
    signal = create(SignalItem, UML.Signal)
    klass = create(ClassItem, UML.Class)
    association = create(AssociationItem)
    connect(association, association.head, signal)
    connect(association, association.tail, klass)

    UML.recipes.set_navigability(association.subject, association.tail_subject, True)

    assert association.tail_subject in signal.subject.ownedAttribute
    assert len(compartments(signal)[0].child.children) == 0
