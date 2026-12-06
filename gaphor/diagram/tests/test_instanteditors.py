from unittest.mock import Mock

import pytest
from gaphas.geometry import Rectangle

import gaphor.diagram.instanteditors as instanteditors
from gaphor import UML
from gaphor.diagram.instanteditors import named_item_editor, valued_item_editor


@pytest.mark.asyncio
async def test_named_item_editor_with_element(
    diagram, element_factory, view, event_manager
):
    item = diagram.create(
        UML.classes.ClassItem, subject=element_factory.create(UML.Class)
    )
    view.selection.hovered_item = item
    await view.update()
    result = named_item_editor(item, view, event_manager)

    assert result is True


@pytest.mark.asyncio
async def test_named_item_editor_with_line(
    diagram, element_factory, view, event_manager
):
    item = diagram.create(
        UML.classes.DependencyItem, subject=element_factory.create(UML.Dependency)
    )
    view.selection.hovered_item = item
    await view.update()
    result = named_item_editor(item, view, event_manager)

    assert result is True


def test_named_item_editor_without_item(diagram, element_factory, view, event_manager):
    item = diagram.create(UML.classes.DependencyItem)
    result = named_item_editor(item, view, event_manager)

    assert result is False


def test_valued_item_editor_without_value(
    diagram, element_factory, event_manager, monkeypatch
):
    subject = element_factory.create(UML.ValueSpecificationAction)
    subject.value = element_factory.create(UML.LiteralString)
    subject.value.value = "initial"
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=subject)
    subject.value = None

    displayed = []
    monkeypatch.setattr(
        instanteditors, "popup_entry", lambda text: displayed.append(text)
    )
    monkeypatch.setattr(instanteditors, "show_popover", lambda *args: None)
    view = Mock(get_item_bounding_box=lambda item: Rectangle(0, 0, 1, 1))

    result = valued_item_editor(item, view, event_manager)

    assert result is True
    assert displayed == [""]


def test_valued_item_editor_with_non_string_value(
    diagram, element_factory, event_manager, monkeypatch
):
    subject = element_factory.create(UML.ValueSpecificationAction)
    subject.value = element_factory.create(UML.LiteralString)
    subject.value.value = "initial"
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=subject)
    subject.value = element_factory.create(UML.LiteralInteger)
    subject.value.value = 42

    displayed = []
    monkeypatch.setattr(
        instanteditors, "popup_entry", lambda text: displayed.append(text)
    )
    monkeypatch.setattr(instanteditors, "show_popover", lambda *args: None)
    view = Mock(get_item_bounding_box=lambda item: Rectangle(0, 0, 1, 1))

    result = valued_item_editor(item, view, event_manager)

    assert result is True
    assert displayed == ["42"]
