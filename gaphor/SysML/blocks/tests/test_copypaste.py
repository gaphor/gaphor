import pytest

from gaphor import UML
from gaphor.core.modeling import Presentation
from gaphor.diagram.copypaste import duplicate_diagram
from gaphor.diagram.tests.fixtures import connect, get_connected
from gaphor.SysML import sysml
from gaphor.SysML.blocks.property import PropertyItem
from gaphor.SysML.blocks.proxyport import ProxyPortItem
from gaphor.SysML.diagramframe import DiagramFrameItem
from gaphor.SysML.toolbox import sysml_diagram_types
from gaphor.UML.deployments import ConnectorItem


@pytest.fixture
def internal_block_diagram(element_factory):
    diagram_type = next(dt for dt in sysml_diagram_types if dt.id == "ibd")
    return diagram_type.create(element_factory, element_factory.create(sysml.Block))


def create_part_with_port(diagram, element_factory):
    frame = next(diagram.select(DiagramFrameItem))
    part = element_factory.create(UML.Property)
    part.type = element_factory.create(sysml.Block)
    frame.subject.ownedAttribute = part

    property_item = diagram.create(PropertyItem, subject=part)
    property_item.change_parent(frame)
    proxy_port_item = diagram.create(ProxyPortItem)
    connect(proxy_port_item, proxy_port_item.handles()[0], property_item)

    return property_item, proxy_port_item


def test_duplicate_internal_block_diagram(internal_block_diagram, element_factory):
    diagram = internal_block_diagram
    property_item, proxy_port_item = create_part_with_port(diagram, element_factory)
    other_property_item, other_proxy_port_item = create_part_with_port(
        diagram, element_factory
    )
    other_property_item.matrix.translate(300, 0)
    connector_item = diagram.create(ConnectorItem)
    connect(connector_item, connector_item.head, proxy_port_item)
    connect(connector_item, connector_item.tail, other_proxy_port_item)
    model_elements = {
        e for e in element_factory.select() if not isinstance(e, Presentation)
    }

    new_diagram = duplicate_diagram(diagram)
    new_frame = next(new_diagram.select(DiagramFrameItem))
    new_property_items = list(new_diagram.select(PropertyItem))
    new_proxy_port_items = list(new_diagram.select(ProxyPortItem))
    new_connector_item = next(new_diagram.select(ConnectorItem))

    assert new_diagram.element is diagram.element
    assert [(type(i), i.subject) for i in new_diagram.ownedPresentation] == [
        (type(i), i.subject) for i in diagram.ownedPresentation
    ]
    assert new_frame.subject is diagram.element
    assert [i.parent for i in new_property_items] == [new_frame, new_frame]
    assert [i.parent for i in new_proxy_port_items] == new_property_items
    assert [
        get_connected(i, i.handles()[0]) for i in new_proxy_port_items
    ] == new_property_items
    assert (
        get_connected(new_connector_item, new_connector_item.head)
        is new_proxy_port_items[0]
    )
    assert (
        get_connected(new_connector_item, new_connector_item.tail)
        is new_proxy_port_items[1]
    )
    assert new_connector_item.subject is connector_item.subject
    assert {
        e for e in element_factory.select() if not isinstance(e, Presentation)
    } == model_elements | {new_diagram}
