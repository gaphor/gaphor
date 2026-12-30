# Property Editor

The Property Editor is an essential part of Gaphor. It allows you to edit
model element in a ways not possible directly in diagrams.

The Property Editor is filled with sections, called property pages.
Property pages roughly follow a model-view-controller pattern.

Each property page is a class that inherits from {obj}`~gaphor.diagram.propertypages.PropertyPageBase`.
The responsibility of the property page is to construct a widget and bind it to a model element or diagram item.
For binding, a GObject {obj}`~gi.repository.GObject.Object` is created, with properties that bind to a template object.

Multiple templates can be contained in one file, that's why they are addressed by name (id), instead of by file name.

## Example

Almost all elements can have a name. The `NamePropertyPage` provides a widget, or

```python
from gaphor.core.modeling import Diagram
from gaphor.diagram.propertypages import PropertyPageBase, PropertyPages, new_resource_builder

# In this case, the properties are read from gaphor/diagram/propertypages.py
new_builder = new_resource_builder("gaphor.diagram")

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
```

The binding object exposes GObject properties and is the link between the model and the view:

`order` is a number that determines the place of the page on the property editor. In this case `10` is a low number: we want the name to be on top.

```python
from gi.repository import GObject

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
```

The bindings object provides the name to the view, and updates the model element if the name is changed.
On the model element, a watcher is created. This watcher triggers a notification if the `name` property of the model element changes. This notification will trigger an update of the name displayed in the property editor.

Finally, the template file contains the actual widget make-up for `name-editor`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<interface>
  <requires lib="gtk" version="4.0"/>

  ...

  <object class="GtkBox" id="name-editor">
    <property name="orientation">vertical</property>
    <property name="baseline-position">top</property>
    <child>
      <object class="GtkLabel">
        <property name="label" translatable="yes">Name</property>
        <property name="xalign">0</property>
        <style>
          <class name="title"/>
        </style>
      </object>
    </child>
    <child>
      <object class="GtkEntry">
        <property name="focusable">1</property>
        <property name="text" bind-source="binding" bind-property="name"
                  bind-flags="bidirectional|sync-create"/>
      </object>
    </child>
    <style>
      <class name="propertypage"/>
    </style>
  </object>

  ...

</interface>
```

Normally property page widgets are contained in a {obj}`~gi.repository.Gtk.Box` (`GtkBox`). The style class
`propertypage` adds some styling, so it looks integrated.

The property `NamePropertyBinding.name` is bound to the `text` property if a {obj}`~gi.repository.Gtk.Entry` (`GtkEntry`) object.

Of course, the name property page also contains unit tests. Those unit tests exercise the template (view), model
and property page object. Have a look at the [tests in the source repository](https://github.com/gaphor/gaphor/blob/main/gaphor/diagram/tests/test_propertypages.py) for some inspiration. We always strive for high coverage,
because that makes code changes, especially code that interacts with visual elements, al lot easier.
