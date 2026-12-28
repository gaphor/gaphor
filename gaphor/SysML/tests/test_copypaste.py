from gaphor.diagram.copypaste import copy_full, paste_link
from gaphor.diagram.tests.fixtures import connect, get_connected
from gaphor.SysML.diagramframe import DiagramFrameItem
from gaphor.SysML.modelinglanguage import SysMLModelingLanguage
from gaphor.UML import Activity, ActivityParameterNode, Parameter
from gaphor.UML.actions.flow import ObjectFlowItem


def activity_diagram_with_parameter_node(element_factory):
    """An activity diagram with a parameter node dragged down along its frame."""
    diagram_type = next(
        t for t in SysMLModelingLanguage().diagram_types if t.id == "act"
    )
    diagram = diagram_type.create(element_factory, element_factory.create(Activity))
    (frame,) = diagram.ownedPresentation
    node = element_factory.create(ActivityParameterNode)
    node.parameter = element_factory.create(Parameter)
    frame.subject.node = node
    (node_item,) = frame.children
    handle = node_item.handles()[0]
    handle.pos = (0, 120)
    connect(node_item, handle, frame)
    return diagram, node_item


def place_on_parent(item):
    item.diagram.update({item, item.parent})
    x, y = item.matrix_i2c.transform_point(*item.handles()[0].pos)
    x0, y0 = item.parent.matrix_i2c.transform_point(0, 0)
    return round(x - x0), round(y - y0)


def test_pasted_diagram_frame_keeps_parameter_node_in_place(element_factory):
    diagram, node_item = activity_diagram_with_parameter_node(element_factory)
    new_diagram = element_factory.create(type(diagram))

    buffer = copy_full(diagram.ownedPresentation, element_factory.lookup)
    new_items = paste_link(buffer, new_diagram)

    new_frame = next(i for i in new_items if isinstance(i, DiagramFrameItem))
    (new_node_item,) = new_frame.children
    assert place_on_parent(new_node_item) == (0, 130)
    assert place_on_parent(node_item) == (0, 130)


def test_pasted_object_flow_stays_connected_to_parameter_node_on_diagram_frame(
    element_factory,
):
    diagram, node_item = activity_diagram_with_parameter_node(element_factory)
    flow_item = diagram.create(ObjectFlowItem)
    connect(flow_item, flow_item.head, node_item)
    new_diagram = element_factory.create(type(diagram))

    buffer = copy_full(diagram.ownedPresentation, element_factory.lookup)
    new_items = paste_link(buffer, new_diagram)

    new_frame = next(i for i in new_items if isinstance(i, DiagramFrameItem))
    new_flow_item = next(i for i in new_items if isinstance(i, ObjectFlowItem))
    (new_node_item,) = new_frame.children
    assert get_connected(new_flow_item, new_flow_item.head) is new_node_item
