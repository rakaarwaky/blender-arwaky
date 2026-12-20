# bpy.types.BlenderProject

# BlenderProject(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.BlenderProject(bpy_struct)`

`active_asset_library`

Index of the asset library being edited in the Project Settings UI (in [-inf, inf], default 0)

**Type:**

int

`active_variable_index`

Index of the currently active variable in the UI (in [-inf, inf], default 0)

**Type:**

int

`asset_libraries`

(default None, readonly)

**Type:**

[`ProjectAssetLibraryCollection`](bpy.types.ProjectAssetLibraryCollection.html#bpy.types.ProjectAssetLibraryCollection)[[`ProjectAssetLibrary`](bpy.types.ProjectAssetLibrary.html#bpy.types.ProjectAssetLibrary)]

`is_dirty`

Whether the project has unsaved changes (default False)

**Type:**

bool

`name`

The project’s name (default “”, never None)

**Type:**

str

`ocio_config`

OpenColorIO configuration to use for this project (default `'BLENDER'`)

- `BLENDER` Blender – The default Blender OpenColorIO configuration. Works with both ACES workflows and Blender specific views and color spaces.
- `ACES_2_0_STUDIO` ACES 2.0 Studio – Academy Color Encoding System 2.0, Studio Config v4.0.0. Less compatible with existing assets and add-ons, but more consistent with other applications using the same configuration.
- `ACES_1_3_STUDIO` ACES 1.3 Studio – Academy Color Encoding System 1.3, Studio Config v2.2.0. Less compatible with existing assets and add-ons, but more consistent with other applications using the same configuration.
- `PATH` Path – OpenColorIO configuration from a file path or ocio:// URI.

**Type:**

Literal[‘BLENDER’, ‘ACES_2_0_STUDIO’, ‘ACES_1_3_STUDIO’, ‘PATH’]

`ocio_config_path`

Path to the OpenColorIO configuration to use for this project. May be an absolute file path, project relative path with {project_root}, or an ocio:// built-in OpenColorIO config (default “”, never None, Supports [template expressions](https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates))

**Type:**

str

`root_path`

The path to the root folder of the project (default “”, readonly, never None)

**Type:**

str

`splash_image_path`

Image to show in the splash screen for this project. Expected size is 1000x500 pixels (default “”, never None, Supports [template expressions](https://docs.blender.org/manual/en/5.3/files/file_paths.html#path-templates))

**Type:**

str

`variables`

The variables in this project (default None, readonly)

**Type:**

[`ProjectVariables`](bpy.types.ProjectVariables.html#bpy.types.ProjectVariables)[[`ProjectVariable`](bpy.types.ProjectVariable.html#bpy.types.ProjectVariable)]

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

| - `BlendData.project` |  |
| --- | --- |
