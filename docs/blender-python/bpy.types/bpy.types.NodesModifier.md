# bpy.types.NodesModifier

# NodesModifier(Modifier)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`Modifier`](bpy.types.Modifier.html#bpy.types.Modifier)

`class bpy.types.NodesModifier(Modifier)`

`bake_directory`

Location on disk where the bake data is stored (default “”, never None, blend relative `//` prefix supported, Supports [template expressions](https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates))

**Type:**

str

`bake_target`

Where to store the baked data (default `'PACKED'`)

- `PACKED` Packed – Pack the baked data into the .blend file.
- `DISK` Disk – Store the baked data in a directory on disk.

**Type:**

Literal[‘PACKED’, ‘DISK’]

`bakes`

All potential bakes, as defined by the assigned Geometry Nodes (default None, readonly)

**Type:**

[`NodesModifierBakes`](bpy.types.NodesModifierBakes.html#bpy.types.NodesModifierBakes)[[`NodesModifierBake`](bpy.types.NodesModifierBake.html#bpy.types.NodesModifierBake)]

`node_group`

Node group that controls what this modifier does

**Type:**

[`NodeTree`](bpy.types.NodeTree.html#bpy.types.NodeTree) | None

`node_warnings`

(default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`NodesModifierWarning`](bpy.types.NodesModifierWarning.html#bpy.types.NodesModifierWarning)]

`open_bake_data_blocks_panel`

(default False)

**Type:**

bool

`open_bake_panel`

(default False)

**Type:**

bool

`open_manage_panel`

(default False)

**Type:**

bool

`open_named_attributes_panel`

(default False)

**Type:**

bool

`open_output_attributes_panel`

(default False)

**Type:**

bool

`open_warnings_panel`

(default False)

**Type:**

bool

`properties`

(readonly)

**Type:**

[`NodesModifierProperties`](bpy.types.NodesModifierProperties.html#bpy.types.NodesModifierProperties) | None

`show_group_selector`

(default False)

**Type:**

bool

`show_manage_panel`

(default False)

**Type:**

bool

`is_input_visible(identifier)`

Check whether an input is currently visible based on modifier settings.

**Parameters:**

**identifier** (*str*) – The identifier of the input (never None)

**Returns:**

Result

**Return type:**

bool

`is_input_used(identifier)`

Check whether an input is currently used based on modifier settings.

**Parameters:**

**identifier** (*str*) – The identifier of the input (never None)

**Returns:**

Result

**Return type:**

bool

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

| - `bpy_struct.id_data` - `Modifier.name` - `Modifier.type` - `Modifier.show_viewport` - `Modifier.show_render` - `Modifier.show_in_editmode` - `Modifier.show_on_cage` | - `Modifier.show_expanded` - `Modifier.is_active` - `Modifier.use_pin_to_last` - `Modifier.is_override_data` - `Modifier.use_apply_on_spline` - `Modifier.execution_time` - `Modifier.persistent_uid` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` | - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` - `Modifier.bl_rna_get_subclass` - `Modifier.bl_rna_get_subclass_py` |
| --- | --- |
