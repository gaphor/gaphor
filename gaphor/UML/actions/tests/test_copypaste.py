import pytest

from gaphor.diagram.copypaste import copy_full, paste_full, paste_link
from gaphor.diagram.tests.fixtures import connect, get_connected
from gaphor.UML import (
    Activity,
    ActivityParameterNode,
    Diagram,
    InputPin,
    JoinNode,
    LiteralInteger,
    ObjectNode,
    Parameter,
)
from gaphor.UML.actions.activity import ActivityItem
from gaphor.UML.actions.flow import ObjectFlowItem


def activity_with_parameter_nodes(diagram, element_factory, *offsets):
    """An activity item with parameter nodes dragged down along its border."""
    activity_item = diagram.create(
        ActivityItem, subject=element_factory.create(Activity)
    )
    activity_item.height = 300
    for number, offset in enumerate(offsets):
        node = element_factory.create(ActivityParameterNode)
        node.parameter = element_factory.create(Parameter)
        node.parameter.name = f"parameter {number}"
        activity_item.subject.node = node
        node_item = next(c for c in activity_item.children if c.subject is node)
        handle = node_item.handles()[0]
        handle.pos = (0, offset)
        connect(node_item, handle, activity_item)
    return activity_item


def places_of_parameter_nodes(activity_item):
    """Parameter name and place on the activity item, for each node item."""
    activity_item.diagram.update({activity_item, *activity_item.children})
    x0, y0 = activity_item.matrix_i2c.transform_point(0, 0)
    return sorted(
        (child.subject.parameter.name, round(x - x0), round(y - y0))
        for child in activity_item.children
        for x, y in [child.matrix_i2c.transform_point(*child.handles()[0].pos)]
    )


def test_shallow_copy_activity_with_parameter(diagram, element_factory):
    activity_item = diagram.create(
        ActivityItem, subject=element_factory.create(Activity)
    )
    node = element_factory.create(ActivityParameterNode)
    activity_item.subject.node = node
    node.parameter = element_factory.create(Parameter)

    copy_data = copy_full({activity_item})

    new_elements = paste_link(copy_data, diagram)
    new_activity_item = next(
        (e for e in new_elements if isinstance(e, ActivityItem)), None
    )

    assert new_activity_item, new_elements
    assert new_activity_item.children
    assert new_activity_item.children[0].subject is node


def test_deep_copy_activity_with_parameter(diagram, element_factory):
    activity_item = diagram.create(
        ActivityItem, subject=element_factory.create(Activity)
    )
    node = element_factory.create(ActivityParameterNode)
    activity_item.subject.node = node
    node.parameter = element_factory.create(Parameter)
    node.parameter.name = "Name"

    copy_data = copy_full({activity_item})
    new_elements = paste_full(copy_data, diagram)
    new_activity_item = next(
        (e for e in new_elements if isinstance(e, ActivityItem)), None
    )

    assert new_activity_item, new_elements
    assert new_activity_item.children
    assert new_activity_item.children[0].subject is not node
    assert new_activity_item.children[0].subject.parameter.name == node.parameter.name


def test_do_not_copy_activity_parameter_node(diagram, element_factory):
    activity_item = diagram.create(
        ActivityItem, subject=element_factory.create(Activity)
    )
    node = element_factory.create(ActivityParameterNode)
    activity_item.subject.node = node
    node.parameter = element_factory.create(Parameter)

    copy_data = copy_full(activity_item.children)

    assert activity_item.children
    assert not copy_data.elements


@pytest.mark.parametrize("paste", [paste_link, paste_full])
def test_pasted_activity_keeps_parameter_nodes_in_place(
    diagram, element_factory, paste
):
    activity_item = activity_with_parameter_nodes(diagram, element_factory, 80, 140)
    other_diagram = element_factory.create(Diagram)

    buffer = copy_full([activity_item], element_factory.lookup)
    new_items = paste(buffer, other_diagram)

    new_activity_item = next(i for i in new_items if isinstance(i, ActivityItem))
    assert places_of_parameter_nodes(new_activity_item) == [
        ("parameter 0", 0, 90),
        ("parameter 1", 0, 150),
    ]
    assert places_of_parameter_nodes(activity_item) == [
        ("parameter 0", 0, 90),
        ("parameter 1", 0, 150),
    ]


@pytest.mark.parametrize("paste", [paste_link, paste_full])
def test_pasted_activity_has_one_item_for_each_parameter_node(
    diagram, element_factory, paste
):
    activity_item = activity_with_parameter_nodes(diagram, element_factory, 80, 140)

    buffer = copy_full([activity_item, *activity_item.children], element_factory.lookup)
    new_items = paste(buffer, diagram)

    new_activity_item = next(i for i in new_items if isinstance(i, ActivityItem))
    assert sorted(
        child.subject.parameter.name for child in new_activity_item.children
    ) == ["parameter 0", "parameter 1"]
    assert len(activity_item.children) == 2


@pytest.mark.parametrize("paste", [paste_link, paste_full])
def test_pasted_object_flow_stays_connected_to_parameter_node(
    diagram, element_factory, paste
):
    activity_item = activity_with_parameter_nodes(diagram, element_factory, 80)
    (node_item,) = activity_item.children
    flow_item = diagram.create(ObjectFlowItem)
    connect(flow_item, flow_item.head, node_item)
    other_diagram = element_factory.create(Diagram)

    buffer = copy_full([activity_item, node_item, flow_item], element_factory.lookup)
    new_items = paste(buffer, other_diagram)

    new_activity_item = next(i for i in new_items if isinstance(i, ActivityItem))
    new_flow_item = next(i for i in new_items if isinstance(i, ObjectFlowItem))
    (new_node_item,) = new_activity_item.children
    assert get_connected(new_flow_item, new_flow_item.head) is new_node_item


def test_object_flow_pasted_in_same_diagram_connects_to_new_parameter_node(
    diagram, element_factory
):
    activity_item = activity_with_parameter_nodes(diagram, element_factory, 80)
    (node_item,) = activity_item.children
    flow_item = diagram.create(ObjectFlowItem)
    connect(flow_item, flow_item.head, node_item)

    buffer = copy_full([activity_item, node_item, flow_item], element_factory.lookup)
    new_items = paste_link(buffer, diagram)

    new_activity_item = next(i for i in new_items if isinstance(i, ActivityItem))
    new_flow_item = next(i for i in new_items if isinstance(i, ObjectFlowItem))
    (new_node_item,) = new_activity_item.children
    assert get_connected(new_flow_item, new_flow_item.head) is new_node_item
    assert get_connected(flow_item, flow_item.head) is node_item


def test_copy_pin(diagram, element_factory):
    pin = element_factory.create(InputPin)
    pin.lowerValue = element_factory.create(LiteralInteger)
    pin.lowerValue.value = 1
    pin.upperValue = element_factory.create(LiteralInteger)
    pin.upperValue.value = 2

    buffer = copy_full({pin})
    paste_full(buffer, diagram)

    new_pin = next(p for p in element_factory.select(InputPin) if p is not pin)

    assert new_pin.lowerValue
    assert new_pin.upperValue
    assert new_pin.lowerValue.value == 1
    assert new_pin.upperValue.value == 2

    assert new_pin.lowerValue is not pin.lowerValue
    assert new_pin.upperValue is not pin.upperValue


def test_copy_object_node(diagram, element_factory):
    node = element_factory.create(ObjectNode)
    node.upperBound = element_factory.create(LiteralInteger)
    node.upperBound.value = 1

    buffer = copy_full({node})
    paste_full(buffer, diagram)

    new_node = next(p for p in element_factory.select(ObjectNode) if p is not node)

    assert new_node.upperBound
    assert new_node.upperBound.value == 1

    assert new_node.upperBound is not node.upperBound


def test_copy_join_node(diagram, element_factory):
    node = element_factory.create(JoinNode)
    node.joinSpec = element_factory.create(LiteralInteger)
    node.joinSpec.value = 1

    buffer = copy_full({node})
    paste_full(buffer, diagram)

    new_node = next(p for p in element_factory.select(JoinNode) if p is not node)

    assert new_node.joinSpec
    assert new_node.joinSpec.value == 1

    assert new_node.joinSpec is not node.joinSpec
