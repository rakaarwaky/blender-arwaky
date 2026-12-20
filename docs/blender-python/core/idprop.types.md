# idprop.types

# ID Property Access (idprop.types)

`class idprop.types.IDPropertyArray`

An array of values with a fixed type, supporting indexing and slicing.

`to_list()`

Return the array as a list.

**Returns:**

The array as a list.

**Return type:**

list[int] | list[float] | list[bool]

`typecode`

The type of the data in the array {‘f’: float (32-bit), ‘d’: double (64-bit), ‘i’: int, ‘b’: bool}. Both ‘f’ and ‘d’ use Python’s `float` type but differ in storage precision.

**Type:**

Literal[‘f’, ‘d’, ‘i’, ‘b’]

Special Methods

`__getitem__(key)`

**Parameters:**

**key** (*int*) – Index or key.

**Return type:**

float | int | bool

`__getitem__(key)`

**Parameters:**

**key** (*slice*) – Index or key.

**Return type:**

list[float] | list[int] | list[bool]

`__len__()`

**Return type:**

int

`__repr__()`

**Return type:**

str

`__setitem__(key, value)`

**Parameters:**
- **key** (*int*) – Index.
- **value** (*float** | **int** | **bool*) – Value to assign.

`class idprop.types.IDPropertyGroup`

A dictionary-like group of ID properties, supporting key access, iteration, and membership testing.

> **Note:**

> Only supports a maximum of 1024 levels of nesting.

`clear()`

Clear all members from this group.

`get(key, default=None)`

Return the value for key, if it exists, else default.

**Parameters:**
- **key** (*str*) – The key to look up.
- **default** (*Any*) – Value to return if *key* is not found.

**Returns:**

The value for the key, or *default* if not found.

**Return type:**

Any

`items()`

Return a view of the items in the group, behaves like dictionary method items.

**Returns:**

A view of the items.

**Return type:**

[`IDPropertyGroupViewItems`](#idprop.types.IDPropertyGroupViewItems)

`keys()`

Return a view of the keys in the group.

**Returns:**

A view of the keys.

**Return type:**

[`IDPropertyGroupViewKeys`](#idprop.types.IDPropertyGroupViewKeys)

`pop(key, default)`

Remove an item from the group, returning a Python representation.

**Raises:**

**KeyError** – When the item doesn’t exist and no *default* is given.

**Parameters:**
- **key** (*str*) – Name of item to remove.
- **default** (*Any*) – Value to return when *key* isn’t found (optional, a `KeyError` is raised when omitted and the key is not found).

**Returns:**

A Python representation of the removed item, or *default*.

**Return type:**

Any

`to_dict()`

Return a purely Python version of the group.

**Returns:**

A dictionary representation of the group.

**Return type:**

dict[str, Any]

`update(other)`

Update key-value pairs from *other*, overwriting existing keys.

> **Note:**

> Unlike `dict.update()`, keyword arguments are not supported.

**Parameters:**

**other** ([`IDPropertyGroup`](#idprop.types.IDPropertyGroup) | dict[str, Any]) – Updates the values in the group with this.

`values()`

Return the values associated with this group.

**Returns:**

A view of the values.

**Return type:**

[`IDPropertyGroupViewValues`](#idprop.types.IDPropertyGroupViewValues)

`name`

The name of this Group.

**Type:**

str

Special Methods

`__contains__(item)`

**Parameters:**

**item** (*object*) – Item to test for membership.

**Return type:**

bool

`__getitem__(key)`

**Parameters:**

**key** (*str*) – Property name.

**Return type:**

Any

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterKeys`](#idprop.types.IDPropertyGroupIterKeys)

`__len__()`

**Return type:**

int

`__repr__()`

**Return type:**

str

`__setitem__(key, value)`

**Parameters:**
- **key** (*str*) – Property name.
- **value** (*Any*) – Value to assign.

`class idprop.types.IDPropertyGroupIterItems`

Iterator over [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) items (key/value pairs).

Special Methods

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterItems`](#idprop.types.IDPropertyGroupIterItems)

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__next__()`

**Return type:**

tuple[str, Any]

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyGroupIterKeys`

Iterator over [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) keys.

Special Methods

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterKeys`](#idprop.types.IDPropertyGroupIterKeys)

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__next__()`

**Return type:**

str

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyGroupIterValues`

Iterator over [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) values.

Special Methods

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterValues`](#idprop.types.IDPropertyGroupIterValues)

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__next__()`

**Return type:**

Any

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyGroupViewItems`

A view of [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) items as key/value pairs (supports `len()`, `in`, iteration, and `reversed()`).

Special Methods

`__contains__(item)`

**Parameters:**

**item** (*object*) – Item to test for membership.

**Return type:**

bool

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterItems`](#idprop.types.IDPropertyGroupIterItems)

`__len__()`

**Return type:**

int

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyGroupViewKeys`

A view of [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) keys (supports `len()`, `in`, iteration, and `reversed()`).

Special Methods

`__contains__(item)`

**Parameters:**

**item** (*object*) – Item to test for membership.

**Return type:**

bool

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterKeys`](#idprop.types.IDPropertyGroupIterKeys)

`__len__()`

**Return type:**

int

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyGroupViewValues`

A view of [`IDPropertyGroup`](#idprop.types.IDPropertyGroup) values (supports `len()`, `in`, iteration, and `reversed()`).

Special Methods

`__contains__(item)`

**Parameters:**

**item** (*object*) – Item to test for membership.

**Return type:**

bool

`__eq__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__hash__()`

**Return type:**

int

`__iter__()`

**Return type:**

[`IDPropertyGroupIterValues`](#idprop.types.IDPropertyGroupIterValues)

`__len__()`

**Return type:**

int

`__ne__(other)`

**Parameters:**

**other** (*object*) – The other operand.

**Return type:**

bool

`__repr__()`

**Return type:**

str

`__str__()`

**Return type:**

str

`class idprop.types.IDPropertyUIManager`

Manages the UI data of an ID property, see [`bpy.types.bpy_struct.id_properties_ui()`](bpy.types.bpy_struct.html#bpy.types.bpy_struct.id_properties_ui).

`as_dict()`

Return a dictionary of the property’s RNA UI data. The fields in the returned dictionary and their types will depend on the property’s type.

**Returns:**

The property’s UI data.

**Return type:**

dict[str, Any]

`clear()`

Remove the RNA UI data from this IDProperty.

`update(*, subtype=None, min=None, max=None, soft_min=None, soft_max=None, precision=None, step=None, default=None, id_type=None, items=None, description=None)`

Update the RNA information of the IDProperty used for interaction and display in the user interface. The required types for many of the keyword arguments depend on the type of the property.

**Parameters:**
- **subtype** (*str** | **None*) – Enumerator in [Property Subtype Items](bpy_types_enum_items/property_subtype_items.html#rna-enum-property-subtype-items).
- **min** (*int** | **float** | **None*) – Minimum value (int & float properties).
- **max** (*int** | **float** | **None*) – Maximum value (int & float properties).
- **soft_min** (*int** | **float** | **None*) – Soft minimum value (int & float properties).
- **soft_max** (*int** | **float** | **None*) – Soft maximum value (int & float properties).
- **precision** (*int** | **None*) – Number of digits to display after the decimal point (float properties).
- **step** (*int** | **float** | **None*) – Step used when dragging the value (int & float properties).
- **default** (*Any*) – Default value, may be a sequence for array properties.
- **id_type** (*str** | **None*) – Enumerator in [Id Type Items](bpy_types_enum_items/id_type_items.html#rna-enum-id-type-items) (ID properties).
- **items** (*Iterable**[**tuple**[**str**, **str**, **str**] **| **tuple**[**str**, **str**, **str**, **int**] **| **tuple**[**str**, **str**, **str**, **str** | **int**, **int**] **| **None**] **| **None*) – Enum items (int properties), see [`bpy.props.EnumProperty()`](bpy.props.html#bpy.props.EnumProperty) for the item format.
- **description** (*str** | **None*) – Tooltip text.

`update_from(ui_manager_source, /)`

Copy UI data from an IDProperty in the source group to a property in this group. If the source property has no UI data, the target UI data will be reset if it exists.

**Parameters:**

**ui_manager_source** ([`IDPropertyUIManager`](#idprop.types.IDPropertyUIManager)) – The UI manager to copy from.

**Raises:**

**TypeError** – If the types of the two properties don’t match.

Special Methods

`__hash__()`

**Return type:**

int

`__repr__()`

**Return type:**

str
