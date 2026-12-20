# bpy.types.KeyMap

# KeyMap(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.KeyMap(bpy_struct)`

Input configuration, including keymaps

`bl_owner_id`

Internal owner (default “”, never None)

**Type:**

str

`is_modal`

Indicates that a keymap is used for translate modal events for an operator (default False, readonly)

**Type:**

bool

`is_user_modified`

Keymap is defined by the user (default False)

**Type:**

bool

`keymap_items`

Items in the keymap, linking an operator to an input event (default None, readonly)

**Type:**

[`KeyMapItems`](bpy.types.KeyMapItems.html#bpy.types.KeyMapItems)[[`KeyMapItem`](bpy.types.KeyMapItem.html#bpy.types.KeyMapItem)]

`modal_event_values`

Give access to the possible event values of this modal keymap’s items (#KeyMapItem.propvalue), for API introspection (default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`EnumPropertyItem`](bpy.types.EnumPropertyItem.html#bpy.types.EnumPropertyItem)]

`name`

Name of the key map (default “”, readonly, never None)

**Type:**

str

`region_type`

Optional region type keymap is associated with (default `'WINDOW'`, readonly)

**Type:**

Literal[[Region Type Items](bpy_types_enum_items/region_type_items.html#rna-enum-region-type-items)]

`show_expanded_children`

Children expanded in the user interface (default False)

**Type:**

bool

`show_expanded_items`

Expanded in the user interface (default False)

**Type:**

bool

`space_type`

Optional space type keymap is associated with (default `'EMPTY'`, readonly)

**Type:**

Literal[[Space Type Items](bpy_types_enum_items/space_type_items.html#rna-enum-space-type-items)]

`active()`

active

**Returns:**

Key Map, Active key map (never None)

**Return type:**

[`KeyMap`](#bpy.types.KeyMap)

`restore_to_default()`

restore_to_default

`restore_item_to_default(item)`

restore_item_to_default

**Parameters:**

**item** ([`KeyMapItem`](bpy.types.KeyMapItem.html#bpy.types.KeyMapItem)) – Item, (never None)

`classmethod bl_rna_get_subclass(id, default=None, /)`

**Parameters:**
- **id** (*str*) – The RNA type identifier.
- **default** ([`bpy.types.Struct`](bpy.types.Struct.html#bpy.types.Struct) | None) – The value to return when not found.

**Returns:**

The RNA type or default when not found.

**Return type:**

[`bpy.types.Struct`](bpy.types.Struct.html#bpy.types.Struct)

`classmethod bl_rna_get_subclass_py(id, default=None, /)`

**Parameters:**
- **id** (*str*) – The RNA type identifier.
- **default** (*type** | **None*) – The value to return when not found.

**Returns:**

The class or default when not found.

**Return type:**

type

## Inherited Properties

| - `bpy_struct.id_data` |  |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` | - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` |
| --- | --- |

## References

| - `GizmoGroup.setup_keymap` - `KeyConfig.keymaps` - `KeyConfigurations.find_item_from_operator` - `KeyMap.active` - `KeyMapItems.find_match` - `KeyMaps.find` | - `KeyMaps.find_match` - `KeyMaps.find_match` - `KeyMaps.find_modal` - `KeyMaps.new` - `KeyMaps.remove` - `WindowManager.popover_end__internal` |
| --- | --- |
