# bpy.types.Library

# Library(ID)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`ID`](bpy.types.ID.html#bpy.types.ID)

`class bpy.types.Library(ID)`

External .blend file from which data is linked

`archive_libraries`

Archive libraries of packed IDs, generated (and owned) by this source library (default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`Library`](#bpy.types.Library)]

`archive_parent_library`

Source library from which this archive of packed IDs was generated (readonly)

**Type:**

[`Library`](#bpy.types.Library) | None

`filepath`

Path to the library .blend file. WARNING: Typically, this value should be considered read-only, changing this path without proper processing afterwards can leave Blender data in an invalid state (default “”, never None, blend relative `//` prefix supported)

**Type:**

str

`is_archive`

This library is an ‘archive’ storage for packed linked IDs originally linked from its ‘archive parent’ library. (default False, readonly)

**Type:**

bool

`is_editable`

Data-blocks in this library are editable despite being linked. Used by brush assets and their dependencies. (default False, readonly)

**Type:**

bool

`needs_liboverride_resync`

True if this library contains library overrides that are linked in current blend-file, and that had to be recursively resynced on load (it is recommended to open and re-save that library blend-file then) (default False)

**Type:**

bool

`packed_file`

(readonly)

**Type:**

[`PackedFile`](bpy.types.PackedFile.html#bpy.types.PackedFile) | None

`parent`

(readonly)

**Type:**

[`Library`](#bpy.types.Library) | None

`version`

Version of Blender the library .blend was saved with (array of 3 items, in [0, inf], default (0, 0, 0), readonly)

**Type:**

[`bpy_prop_array`](bpy.types.bpy_prop_array.html#bpy.types.bpy_prop_array)[int]

`users_id`

ID data-blocks that use this library

**Type:**

tuple[[`ID`](bpy.types.ID.html#bpy.types.ID), …]

> **Note:**

> Takes `O(n)` time, where `n` is the total number of all linkable ID types in `bpy.data`.

(readonly)

`reload()`

Reload this library and all its linked data-blocks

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

| - `bpy_struct.id_data` - `ID.name` - `ID.name_full` - `ID.id_type` - `ID.session_uid` - `ID.deep_hash` - `ID.is_evaluated` - `ID.original` - `ID.users` - `ID.use_fake_user` - `ID.use_extra_user` - `ID.is_embedded_data` | - `ID.is_linked_packed` - `ID.is_missing` - `ID.is_runtime_data` - `ID.is_editable` - `ID.tag` - `ID.is_library_indirect` - `ID.library` - `ID.library_weak_reference` - `ID.asset_data` - `ID.override_library` - `ID.preview` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` | - `bpy_struct.type_recast` - `bpy_struct.values` - `ID.bl_system_properties_get` - `ID.rename` - `ID.evaluated_get` - `ID.copy` - `ID.asset_mark` - `ID.asset_clear` - `ID.asset_generate_preview` - `ID.override_create` - `ID.override_hierarchy_create` - `ID.user_clear` - `ID.user_remap` - `ID.make_local` - `ID.user_of_id` - `ID.animation_data_create` - `ID.animation_data_clear` - `ID.update_tag` - `ID.preview_ensure` - `ID.bl_rna_get_subclass` - `ID.bl_rna_get_subclass_py` |
| --- | --- |

## References

| - `BlendData.libraries` - `BlendDataLibraries.remove` - `BlendImportContextItem.source_library` - `CollectionImport.archive_library` | - `ID.library` - `Library.archive_libraries` - `Library.archive_parent_library` - `Library.parent` |
| --- | --- |
