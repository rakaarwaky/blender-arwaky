# bpy.types.UserAssetLibrary

# UserAssetLibrary(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

Subclasses

- [PreferencesAssetLibrary(UserAssetLibrary)](bpy.types.PreferencesAssetLibrary.html)
- [ProjectAssetLibrary(UserAssetLibrary)](bpy.types.ProjectAssetLibrary.html)

`class bpy.types.UserAssetLibrary(bpy_struct)`

Settings to define a reusable library for Asset Browsers to use

`auth_token`

Personal authentication token, may be required by some asset libraries (default “”, never None)

**Type:**

str

`enabled`

Enable the asset library (default True)

**Type:**

bool

`extension_id`

Identifier of the extension defining this asset library (repository module and package ID), empty for user defined libraries (default “”, never None)

**Type:**

str

`import_method`

Determine how the asset will be imported, unless overridden by the Asset Browser (default `'PACK'`)

**Type:**

Literal[[Asset Import Method Items](bpy_types_enum_items/asset_import_method_items.html#rna-enum-asset-import-method-items)]

`invalid_uuid`

If the UUID is invalid for the asset, the invalid string will be available here. (default “”, readonly, never None)

**Type:**

str

`is_project_defined`

Signifies if the asset library is defined by a project (default False, readonly)

**Type:**

bool

`name`

Identifier (not necessarily unique) for the asset library (default “”, never None)

**Type:**

str

`remote_url`

Remote URL to the asset library (default “”, never None)

**Type:**

str

`use_auth_token`

Asset library requires an authentication token (default False)

**Type:**

bool

`use_relative_path`

Use relative path when linking assets from this asset library (default True)

**Type:**

bool

`use_remote_url`

Synchronize the asset library with a remote URL (default False, readonly)

**Type:**

bool

`uuid`

The unique identifier for the asset library (default “”, readonly, never None)

**Type:**

str

`is_available()`

Check if this asset library can be used, this matches “enabled” except asset libraries defined by extensions also require their repository to be enabled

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

| - `bpy_struct.id_data` |  |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` | - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` |
| --- | --- |

## References

| - `AssetLibrary.user_library` - `AssetLibraryCollection.active` - `AssetLibraryCollection.new` | - `AssetLibraryCollection.remove` - `PreferencesFilePaths.asset_libraries` |
| --- | --- |
