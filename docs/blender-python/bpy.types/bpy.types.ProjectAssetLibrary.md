# bpy.types.ProjectAssetLibrary

# ProjectAssetLibrary(UserAssetLibrary)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`UserAssetLibrary`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary)

`class bpy.types.ProjectAssetLibrary(UserAssetLibrary)`

Settings to define a reusable library for Asset Browsers to use

`path`

Path to a directory with .blend files to use as an asset library (default “”, never None, Supports [template expressions](https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates))

**Type:**

str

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

| - `bpy_struct.id_data` - `UserAssetLibrary.name` - `UserAssetLibrary.enabled` - `UserAssetLibrary.remote_url` - `UserAssetLibrary.import_method` - `UserAssetLibrary.use_relative_path` - `UserAssetLibrary.use_remote_url` | - `UserAssetLibrary.use_auth_token` - `UserAssetLibrary.auth_token` - `UserAssetLibrary.is_project_defined` - `UserAssetLibrary.extension_id` - `UserAssetLibrary.uuid` - `UserAssetLibrary.invalid_uuid` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` | - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` - `UserAssetLibrary.is_available` - `UserAssetLibrary.bl_rna_get_subclass` - `UserAssetLibrary.bl_rna_get_subclass_py` |
| --- | --- |

## References

| - `BlenderProject.asset_libraries` - `ProjectAssetLibraryCollection.new` | - `ProjectAssetLibraryCollection.remove` |
| --- | --- |
