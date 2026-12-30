"""Adapters for the Property Editor.

To register property pages implemented in this module, it is imported in
gaphor.adapter package.
"""

from __future__ import annotations

import abc
import html
import textwrap
import typing
from collections.abc import Callable, Iterator

import gaphas.item
from gaphas.segment import Segment
from gi.repository import GObject, Gtk

from gaphor.core import Transaction
from gaphor.core.modeling import Base, Diagram, Presentation
from gaphor.i18n import gettext, translated_ui_string


class LabelValue(GObject.Object):
    __gtype_name__ = "LabelValue"

    def __init__(self, label, value):
        super().__init__()
        self._label = label
        self._value = value

    @GObject.Property(type=str)
    def label(self):
        return self._label

    @property
    def value(self):
        return self._value


class _NewBuilder(typing.Protocol):
    def __call__(  # type: ignore[explicit-any]
        self,
        *object_ids: str,
        signals: dict[str, tuple[Callable] | tuple[Callable, typing.Any]] | None = None,
        binding: GObject.Object | dict[str, GObject.Object] | None = None,
    ) -> Gtk.Builder: ...


def new_resource_builder(
    package: str, property_pages: str = "propertypages"
) -> _NewBuilder:
    def new_builder(*object_ids, signals=None, binding=None):
        builder = Gtk.Builder(signals)

        if isinstance(binding, dict):
            for name, obj in binding.items():
                builder.expose_object(name, obj)
        elif binding:
            builder.expose_object("binding", binding)

        builder.add_objects_from_string(
            translated_ui_string(package, f"{property_pages}.ui"), object_ids
        )
        return builder

    return new_builder


new_builder = new_resource_builder("gaphor.diagram")


class _PropertyPages:
    """Generic handler for property pages.

    Property pages are collected on type.
    """

    def __init__(self) -> None:
        self.pages: list[tuple[type[Base], type[PropertyPageBase]]] = []
        self.replaced: set[tuple[type[Base], type[PropertyPageBase]]] = set()

    def register(
        self, subject_type: type[Base], page: type[PropertyPageBase] | None = None
    ):
        def reg(page):
            if page.__base__ is not PropertyPageBase:
                self.replaced.add((subject_type, page.__base__))
            self.pages.append((subject_type, page))
            return page

        return reg(page) if page else reg

    def find(self, subject: Base) -> Iterator[type[PropertyPageBase]]:
        for subject_type, page in self.pages:
            if (
                isinstance(subject, subject_type)
                and (type(subject), page) not in self.replaced
            ):
                yield page


PropertyPages = _PropertyPages()


class PropertyPageBase(abc.ABC):
    """A property page which can display itself in a notebook."""

    order = 100  # Order number, used for ordered display

    def __init__(self):
        super().__init__()

    @abc.abstractmethod
    def construct(self) -> Gtk.Widget | None:
        """Create the page (Gtk.Widget) that belongs to the Property page.

        Returns the page's toplevel widget (Gtk.Widget).
        """

    def close(self) -> None:  # noqa: B027
        """Called when a property page is removed.

        This allows us to clean up.
        """


def help_link(builder, help_widget, popover):
    """Show the help popover for a `Help` link in the property page."""

    def on_activate(*_args):
        builder.get_object(popover).set_visible(True)

    help = builder.get_object(help_widget)
    click_handler = Gtk.GestureClick.new()
    click_handler.connect("released", on_activate)
    help.add_controller(click_handler)


def handler_blocking(widget, event_name, widget_handler):
    changed_id = widget.connect(event_name, widget_handler)

    def handler_wrapper(func):
        def _handler(event):
            widget.handler_block(changed_id)
            func(event)
            widget.handler_unblock(changed_id)

        return _handler

    return handler_wrapper


def _do_unparent(widget, _pspec, watcher):
    if not widget.props.parent:
        watcher.unsubscribe_all()


def unsubscribe_all_on_destroy(widget, watcher):
    widget.connect("notify::parent", _do_unparent, watcher)
    return widget


class TypeLabelPropertyBinding(GObject.Object):
    def __init__(self, subject):
        super().__init__()
        self.subject = subject

    @GObject.Property(type=str)
    def name(self) -> str:
        return gettext(self.subject.__class__.__name__)


@PropertyPages.register(Base)
class TypeLabelPropertyPage(PropertyPageBase):
    order = 0

    def __init__(self, subject):
        super().__init__()
        self.subject = subject.subject if isinstance(subject, Presentation) else subject

    def construct(self):
        if not self.subject:
            return

        builder = new_builder(
            "type-label-editor",
            binding=TypeLabelPropertyBinding(self.subject),
        )

        return builder.get_object("type-label-editor")


class NamePropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("name", lambda *_: self.notify("name"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def name(self) -> str:
        return self.subject.name or ""

    @name.setter  # type: ignore[no-redef]
    def name(self, name: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.name = name


@PropertyPages.register(Diagram)
class NamePropertyPage(PropertyPageBase):
    """An adapter which works for any named item view.

    It also sets up a table view which can be extended.
    """

    order = 10

    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        builder = new_builder(
            "name-editor",
            binding=NamePropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("name-editor")


class LineStylePropertyBinding(GObject.Object):
    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager
        self.watcher = item.watcher()
        self.watcher.watch("orthogonal", lambda *_: self.notify("orthogonal"))
        self.watcher.watch("horizontal", lambda *_: self.notify("horizontal"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=bool, default=False)
    def orthogonal(self) -> bool:
        return self.item.orthogonal

    @orthogonal.setter  # type: ignore[no-redef]
    def orthogonal(self, orthogonal: bool):
        with Transaction(self.event_manager):
            if len(self.item.handles()) < 3:
                line_segment = Segment(self.item, self.item.diagram)
                line_segment.split_segment(0)
            self.item.orthogonal = orthogonal
            self.item.request_update()

    @GObject.Property(type=bool, default=False)
    def horizontal(self) -> bool:
        return self.item.horizontal

    @horizontal.setter  # type: ignore[no-redef]
    def horizontal(self, horizontal: bool):
        with Transaction(self.event_manager):
            self.item.horizontal = horizontal
            self.item.request_update()


@PropertyPages.register(gaphas.item.Line)
class LineStylePage(PropertyPageBase):
    """Basic line orientation properties."""

    order = 400

    def __init__(self, item, event_manager):
        super().__init__()
        self.item = item
        self.event_manager = event_manager

    def construct(self):
        builder = new_builder(
            "line-editor",
            binding=LineStylePropertyBinding(self.item, self.event_manager),
        )

        return builder.get_object("line-editor")


class NotePropertyBinding(GObject.Object):
    def __init__(self, subject, event_manager):
        super().__init__()
        self.subject = subject
        self.event_manager = event_manager
        self.watcher = subject.watcher()
        self.watcher.watch("note", lambda *_: self.notify("note"))

    def do_dispose(self):
        self.watcher.unsubscribe_all()

    @GObject.Property(type=str)
    def note(self) -> str:
        return self.subject.note or ""

    @note.setter  # type: ignore[no-redef]
    def note(self, note: str):
        with Transaction(self.event_manager, context="editing"):
            self.subject.note = note


class NotePropertyPage(PropertyPageBase):
    """A facility to add a little note/remark."""

    order = 300

    def __init__(self, subject, event_manager):
        self.subject = subject.subject if isinstance(subject, Presentation) else subject
        self.event_manager = event_manager

    def construct(self):
        if not self.subject:
            return

        builder = new_builder(
            "note-editor",
            binding=NotePropertyBinding(self.subject, self.event_manager),
        )

        return builder.get_object("note-editor")


class InternalsPropertyBinding(GObject.Object):
    def __init__(self, subject):
        super().__init__()
        self.subject = subject

    @GObject.Property(type=str)
    def text(self) -> str:
        subject = self.subject

        if not subject:
            return gettext("No focused item.")

        if isinstance(subject, Presentation):
            presentation_text = html.escape(
                textwrap.dedent(
                    f"""\
                {gettext("Presentation")}:
                  {gettext("class")}: {presentation_class(subject)}
                  {gettext("id")}: {subject.id}"""
                )
            )
            element = subject.subject
        else:
            presentation_text = ""
            element = subject

        element_text = (
            html.escape(
                textwrap.dedent(
                    f"""\
                {gettext("Model Element")}:
                  {gettext("qname")}: {".".join(map(str, getattr(element, "qualifiedName", ["-"])))}
                  {gettext("class")}: {model_element_class(element)}
                  {gettext("id")}: {element.id}"""
                )
            )
            if element
            else ""
        )

        return (
            (presentation_text + "\n\n" + element_text)
            if presentation_text and element_text
            else (presentation_text or element_text)
        )


@PropertyPages.register(Base)
class InternalsPropertyPage(PropertyPageBase):
    """Show internals.

    This info may come in handy if you want to code.
    """

    order = 500

    def __init__(self, subject):
        self.subject = subject

    def construct(self):
        builder = new_builder(
            "internals-editor", binding=InternalsPropertyBinding(self.subject)
        )

        return builder.get_object("internals-editor")


def presentation_class(subject):
    t = type(subject)
    if t.__module__.startswith("gaphor.UML."):
        return f"gaphor.UML.diagramitems.{t.__name__}"
    elif t.__module__.startswith("gaphor.SysML."):
        return f"gaphor.SysML.diagramitems.{t.__name__}"
    elif t.__module__.startswith("gaphor.RAAML."):
        return f"gaphor.RAAML.diagramitems.{t.__name__}"
    return f"{t.__module__}.{t.__name__}"


def model_element_class(subject):
    t = type(subject)
    if t.__module__ == "gaphor.UML.uml":
        return f"gaphor.UML.{t.__name__}"
    return f"{t.__module__}.{t.__name__}"
