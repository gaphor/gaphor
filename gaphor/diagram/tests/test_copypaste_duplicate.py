from gaphor import UML
from gaphor.diagram.copypaste import duplicate_diagram
from gaphor.diagram.general.simpleitem import Box
from gaphor.diagram.tests.fixtures import get_connected
from gaphor.diagram.tests.test_copypaste_link import two_classes_and_a_generalization
from gaphor.UML.classes import ClassItem, GeneralizationItem
from gaphor.UML.deployments import ArtifactItem, NodeItem
from gaphor.UML.general import DiagramItem


def test_duplicate_diagram_shows_the_same_model_elements(diagram, element_factory):
    two_classes_and_a_generalization(diagram, element_factory)

    new_diagram = duplicate_diagram(diagram)

    assert new_diagram is not diagram
    assert [(type(i), i.subject) for i in new_diagram.ownedPresentation] == [
        (type(i), i.subject) for i in diagram.ownedPresentation
    ]
    assert not set(new_diagram.ownedPresentation) & set(diagram.ownedPresentation)
    assert len(element_factory.lselect(UML.Class)) == 2
    assert len(element_factory.lselect(UML.Generalization)) == 1


def test_duplicate_diagram_connects_lines_to_the_new_items(diagram, element_factory):
    gen_cls_item, spc_cls_item, _ = two_classes_and_a_generalization(
        diagram, element_factory
    )

    new_diagram = duplicate_diagram(diagram)
    new_gen_item = next(new_diagram.select(GeneralizationItem))
    head = get_connected(new_gen_item, new_gen_item.head)
    tail = get_connected(new_gen_item, new_gen_item.tail)

    assert head.diagram is new_diagram
    assert tail.diagram is new_diagram
    assert head.subject is gen_cls_item.subject
    assert tail.subject is spc_cls_item.subject


def test_duplicate_diagram_does_not_change_the_original(diagram, element_factory):
    gen_cls_item, spc_cls_item, gen_item = two_classes_and_a_generalization(
        diagram, element_factory
    )

    duplicate_diagram(diagram)

    assert list(diagram.ownedPresentation) == [gen_cls_item, spc_cls_item, gen_item]
    assert get_connected(gen_item, gen_item.head) is gen_cls_item
    assert get_connected(gen_item, gen_item.tail) is spc_cls_item


def test_duplicate_diagram_keeps_position_and_size(diagram, element_factory):
    cls_item = diagram.create(ClassItem, subject=element_factory.create(UML.Class))
    cls_item.matrix.translate(120, 80)
    cls_item.width = 240
    cls_item.height = 160

    new_diagram = duplicate_diagram(diagram)
    (new_cls_item,) = new_diagram.ownedPresentation

    assert new_cls_item.matrix.tuple() == cls_item.matrix.tuple()
    assert new_cls_item.width == 240
    assert new_cls_item.height == 160


def test_duplicate_diagram_keeps_nested_items(diagram, element_factory):
    node_item = diagram.create(NodeItem, subject=element_factory.create(UML.Node))
    artifact_item = diagram.create(
        ArtifactItem, subject=element_factory.create(UML.Artifact)
    )
    artifact_item.change_parent(node_item)

    new_diagram = duplicate_diagram(diagram)
    new_node_item = next(new_diagram.select(NodeItem))
    new_artifact_item = next(new_diagram.select(ArtifactItem))

    assert new_artifact_item.parent is new_node_item
    assert list(new_node_item.children) == [new_artifact_item]
    assert artifact_item.parent is node_item


def test_duplicate_diagram_with_item_without_subject(diagram):
    diagram.create(Box)

    new_diagram = duplicate_diagram(diagram)

    assert [type(i) for i in new_diagram.ownedPresentation] == [Box]


def test_duplicate_diagram_has_same_name_type_and_owner(element_factory):
    package = element_factory.create(UML.Package)
    diagram = element_factory.create(UML.ClassDiagram)
    diagram.name = "Overview"
    diagram.element = package

    new_diagram = duplicate_diagram(diagram)

    assert type(new_diagram) is UML.ClassDiagram
    assert new_diagram.name == "Overview"
    assert new_diagram.diagramType == "cls"
    assert new_diagram.element is package
    assert list(package.ownedDiagram) == [diagram, new_diagram]


def test_duplicate_diagram_without_owner(diagram):
    new_diagram = duplicate_diagram(diagram)

    assert new_diagram.element is None


def test_duplicate_diagram_does_not_copy_linked_diagram(diagram, element_factory):
    linked_diagram = element_factory.create(UML.Diagram)
    linked_diagram.create(ClassItem, subject=element_factory.create(UML.Class))
    diagram.create(DiagramItem, subject=linked_diagram)

    new_diagram = duplicate_diagram(diagram)
    (new_diagram_item,) = new_diagram.ownedPresentation

    assert new_diagram_item.subject is linked_diagram
    assert len(linked_diagram.ownedPresentation) == 1
    assert len(element_factory.lselect(UML.Diagram)) == 3
