# bpy.types.BlendFileColorspace

# BlendFileColorspace(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.BlendFileColorspace(bpy_struct)`

Information about the color space used for data-blocks in a blend file

`is_failed_opencolorio_config`

The requested OpenColorIO config failed to load (default False, readonly)

**Type:**

bool

`is_missing_opencolorio_config`

A color space, view or display was not found, which likely means the OpenColorIO config used to create this blend file is missing (default False, readonly)

**Type:**

bool

`ocio_config_path`

File path or URI of the OpenColorIO configuration currently in use (default “”, readonly, never None)

**Type:**

str

`ocio_config_source`

Where the OpenColorIO configuration came from (default `'BLENDER_OCIO'`, readonly)

- `BLENDER_OCIO` BLENDER_OCIO environment variable – The BLENDER_OCIO environment variable.
- `OCIO` OCIO environment variable – The OCIO environment variable.
- `PROJECT` Project – The active project’s OpenColorIO configuration setting.
- `BLENDER` Blender – The OpenColorIO configuration bundled with Blender.
- `FALLBACK` Fallback – The built-in fallback configuration, if loading other configurations failed.

**Type:**

Literal[‘BLENDER_OCIO’, ‘OCIO’, ‘PROJECT’, ‘BLENDER’, ‘FALLBACK’]

`working_space`

Color space used for all scene linear colors in this file, and for compositing, shader and geometry nodes processing (readonly)

- `Linear Rec.709` Linear Rec.709 – Linear BT.709 with illuminant D65 white point.
- `Linear Rec.2020` Linear Rec.2020 – Linear BT.2020 with illuminant D65 white point.
- `ACEScg` ACEScg – Linear AP1 with ACES white point.

**Type:**

Literal[‘Linear Rec.709’, ‘Linear Rec.2020’, ‘ACEScg’]

`working_space_interop_id`

Unique identifier for common color spaces, as defined by the Color Interop Forum. May be empty if there is no interop ID for the working space. Common values are lin_rec709_scene, lin_rec2020_scene and lin_ap1_scene (for ACEScg) (default “”, readonly, never None)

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

| - `bpy_struct.id_data` |  |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` | - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` |
| --- | --- |

## References

| - `BlendData.colorspace` |  |
| --- | --- |
