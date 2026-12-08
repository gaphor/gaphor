# ruff: noqa: F401,F811

from unittest.mock import Mock

import pytest

from gaphor import UML
from gaphor.UML.actions import actionseditors
from gaphor.UML.actions.actionseditors import (
    activity_parameter_node_item_editor,
    fork_node_item_editor,
    valued_item_editor,
)


def _entry(text):
    entry = Mock()
    entry.get_buffer.return_value.get_text.return_value = text
    return entry


@pytest.mark.asyncio
async def test_activity_parameter_node_item_editor(
    diagram, element_factory, view, event_manager
):
    item = diagram.create(
        UML.actions.ActivityParameterNodeItem,
        subject=element_factory.create(UML.ActivityParameterNode),
    )
    item.subject.parameter = element_factory.create(UML.Parameter)
    view.selection.hovered_item = item
    await view.update()
    result = activity_parameter_node_item_editor(item, view, event_manager)

    assert result is True


def test_fork_node_item_editor(diagram, element_factory, view, event_manager):
    item = diagram.create(
        UML.actions.ForkNodeItem, subject=element_factory.create(UML.ForkNode)
    )
    view.selection.hovered_item = item
    result = fork_node_item_editor(item, view, event_manager)

    assert result is False


@pytest.mark.asyncio
async def test_join_node_item_editor(diagram, element_factory, view, event_manager):
    item = diagram.create(
        UML.actions.ForkNodeItem, subject=element_factory.create(UML.JoinNode)
    )
    view.selection.hovered_item = item
    await view.update()
    result = fork_node_item_editor(item, view, event_manager)

    assert result is True


def test_valued_item_editor(diagram, element_factory, view, event_manager, monkeypatch):
    action = element_factory.create(UML.ValueSpecificationAction)
    action.value = element_factory.create(UML.LiteralString)
    action.value.value = "existing"
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=action)

    monkeypatch.setattr(actionseditors, "popup_entry", lambda text, *args: _entry(text))
    monkeypatch.setattr(
        actionseditors, "show_popover", lambda widget, view, box, commit: None
    )

    result = valued_item_editor(item, view, event_manager)

    assert result is True


def test_valued_item_editor_commits_literal_string(
    diagram, element_factory, view, event_manager, monkeypatch
):
    action = element_factory.create(UML.ValueSpecificationAction)
    action.value = element_factory.create(UML.LiteralString)
    action.value.value = "old"
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=action)

    entry = _entry("new value")

    def fake_show_popover(widget, view, box, commit):
        commit()

    monkeypatch.setattr(actionseditors, "popup_entry", lambda text, *args: entry)
    monkeypatch.setattr(actionseditors, "show_popover", fake_show_popover)

    result = valued_item_editor(item, view, event_manager)

    assert result is True
    assert isinstance(action.value, UML.LiteralString)
    assert action.value.value == "new value"


def test_valued_item_editor_without_value(
    diagram, element_factory, view, event_manager, monkeypatch
):
    action = element_factory.create(UML.ValueSpecificationAction)
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=action)

    displayed = []

    def fake_popup_entry(text, *args):
        displayed.append(text)
        return _entry(text)

    monkeypatch.setattr(actionseditors, "popup_entry", fake_popup_entry)
    monkeypatch.setattr(
        actionseditors, "show_popover", lambda widget, view, box, commit: None
    )

    result = valued_item_editor(item, view, event_manager)

    assert result is True
    assert displayed == [""]


def test_valued_item_editor_with_non_string_value(
    diagram, element_factory, view, event_manager, monkeypatch
):
    action = element_factory.create(UML.ValueSpecificationAction)
    action.value = element_factory.create(UML.LiteralInteger)
    action.value.value = 42
    item = diagram.create(UML.actions.ValueSpecificationActionItem, subject=action)

    displayed = []

    def fake_popup_entry(text, *args):
        displayed.append(text)
        return _entry(text)

    monkeypatch.setattr(actionseditors, "popup_entry", fake_popup_entry)
    monkeypatch.setattr(
        actionseditors, "show_popover", lambda widget, view, box, commit: None
    )

    result = valued_item_editor(item, view, event_manager)

    assert result is True
    assert displayed == ["42"]
