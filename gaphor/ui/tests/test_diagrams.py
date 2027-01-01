import math

import pytest

from gaphor import UML
from gaphor.ui.diagrams import Diagrams
from gaphor.ui.toolbox import Toolbox


@pytest.fixture
def diagram_actions(event_manager, element_factory, modeling_language, properties):
    toolbox = Toolbox(event_manager, properties, modeling_language)
    return Diagrams(
        event_manager, element_factory, properties, modeling_language, toolbox
    )


@pytest.mark.parametrize("rotation", [0, math.pi / 2], ids=["vertical", "horizontal"])
@pytest.mark.parametrize(
    ("action", "expected"),
    [
        ("move_left_small", (-1, 0)),
        ("move_right_small", (1, 0)),
        ("move_up_small", (0, -1)),
        ("move_down_small", (0, 1)),
    ],
)
@pytest.mark.asyncio
async def test_keyboard_moves_join_node_in_diagram_directions(
    action,
    expected,
    rotation,
    diagram,
    element_factory,
    diagram_actions,
    view,
    monkeypatch,
):
    item = diagram.create(
        UML.actions.ForkNodeItem,
        subject=element_factory.create(UML.JoinNode),
    )
    item.matrix.rotate(rotation)

    view.selection.select_items(item)
    monkeypatch.setattr(diagram_actions, "get_current_view", lambda: view)
    monkeypatch.setattr(diagram_actions, "get_current_diagram", lambda: diagram)

    await view.update()
    before = item.matrix_i2c.transform_point(0, 0)

    getattr(diagram_actions, action)()
    await view.update()
    after = item.matrix_i2c.transform_point(0, 0)

    displacement = (after[0] - before[0], after[1] - before[1])
    assert displacement == pytest.approx(expected, abs=1e-6)
