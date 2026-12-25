from gaphor import UML
from gaphor.diagram.instanteditors import instant_editor, popup_entry, show_popover
from gaphor.transaction import Transaction
from gaphor.UML.actions.action import ValueSpecificationActionItem
from gaphor.UML.actions.activity import ActivityParameterNodeItem
from gaphor.UML.actions.activitynodes import ForkNodeItem
from gaphor.UML.recipes import get_literal_value_as_string


@instant_editor.register(ForkNodeItem)
def fork_node_item_editor(item, view, event_manager, pos=None) -> bool:
    """Text edit support for Named items."""

    subject = item.subject
    if not isinstance(subject, UML.JoinNode):
        return False

    join_spec = subject.joinSpec or ""
    box = view.get_item_bounding_box(view.selection.hovered_item)
    entry = popup_entry(join_spec)

    def update_text():
        with Transaction(event_manager, context="editing"):
            item.subject.joinSpec = entry.get_buffer().get_text()

    show_popover(entry, view, box, update_text)
    return True


@instant_editor.register(ActivityParameterNodeItem)
def activity_parameter_node_item_editor(
    item: ActivityParameterNodeItem, view, event_manager, pos=None
) -> bool:
    subject = item.subject
    if not subject or not subject.parameter:
        return False

    name = subject.parameter.name or ""
    box = view.get_item_bounding_box(view.selection.hovered_item)
    entry = popup_entry(name)

    def update_text():
        with Transaction(event_manager, context="editing"):
            item.subject.parameter.name = entry.get_buffer().get_text()

    show_popover(entry, view, box, update_text)
    return True


@instant_editor.register(ValueSpecificationActionItem)
def valued_item_editor(
    item: ValueSpecificationActionItem, view, event_manager, pos=None
) -> bool:
    """Text edit support for Valued items."""

    subject = item.subject
    if not subject:
        return False

    value = get_literal_value_as_string(subject.value) or ""
    box = view.get_item_bounding_box(item)
    entry = popup_entry(value)

    def update_text():
        raw_str = entry.get_buffer().get_text().strip()
        with Transaction(event_manager, context="editing"):
            lit_str = item.subject.model.create(UML.LiteralString)
            lit_str.value = raw_str
            item.subject.value = lit_str

    show_popover(entry, view, box, update_text)
    return True
