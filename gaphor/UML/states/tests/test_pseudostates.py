import pytest

from gaphor import UML
from gaphor.diagram.tools.itemtool import find_item_and_handle_at_point
from gaphor.UML.states.pseudostates import PSEUDOSTATE_SHAPE, PseudostateItem


def test_initial_pseudostate(create):
    item = create(PseudostateItem, UML.Pseudostate)
    assert "initial" == item.subject.kind


def test_history_pseudostate(create):
    """Test creation of initial pseudostate."""
    item = create(PseudostateItem, UML.Pseudostate)
    # history setting is done in the DiagramToolbox factory:
    item.subject.kind = "shallowHistory"
    assert "shallowHistory" == item.subject.kind


@pytest.mark.parametrize("kind", UML.Pseudostate.kind.type)
def test_all_pseudostates_are_supported(kind):
    assert kind in PSEUDOSTATE_SHAPE


@pytest.mark.asyncio
async def test_entry_point_can_be_hit_on_canvas(create, view):
    item = create(PseudostateItem, UML.Pseudostate)
    item.subject.kind = "entryPoint"

    view.request_update((item,))
    await view.update()
    position = view.get_matrix_i2v(item).transform_point(
        item.width / 2, item.height / 2
    )

    assert find_item_and_handle_at_point(view, position) == (item, None)
