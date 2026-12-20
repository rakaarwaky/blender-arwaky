# bpy.types.LineStyleGeometryModifier

# LineStyleGeometryModifier(LineStyleModifier)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`LineStyleModifier`](bpy.types.LineStyleModifier.html#bpy.types.LineStyleModifier)

Subclasses

- [LineStyleGeometryModifier_2DOffset(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_2DOffset.html)
- [LineStyleGeometryModifier_2DTransform(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_2DTransform.html)
- [LineStyleGeometryModifier_BackboneStretcher(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_BackboneStretcher.html)
- [LineStyleGeometryModifier_BezierCurve(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_BezierCurve.html)
- [LineStyleGeometryModifier_Blueprint(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_Blueprint.html)
- [LineStyleGeometryModifier_GuidingLines(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_GuidingLines.html)
- [LineStyleGeometryModifier_PerlinNoise1D(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_PerlinNoise1D.html)
- [LineStyleGeometryModifier_PerlinNoise2D(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_PerlinNoise2D.html)
- [LineStyleGeometryModifier_Polygonalization(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_Polygonalization.html)
- [LineStyleGeometryModifier_Sampling(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_Sampling.html)
- [LineStyleGeometryModifier_Simplification(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_Simplification.html)
- [LineStyleGeometryModifier_SinusDisplacement(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_SinusDisplacement.html)
- [LineStyleGeometryModifier_SpatialNoise(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_SpatialNoise.html)
- [LineStyleGeometryModifier_TipRemover(LineStyleGeometryModifier)](bpy.types.LineStyleGeometryModifier_TipRemover.html)

`class bpy.types.LineStyleGeometryModifier(LineStyleModifier)`

Base type to define stroke geometry modifiers

`name`

Name of the modifier (default “”, never None)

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

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` | - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` - `LineStyleModifier.bl_rna_get_subclass` - `LineStyleModifier.bl_rna_get_subclass_py` |
| --- | --- |

## References

| - `FreestyleLineStyle.geometry_modifiers` - `LineStyleGeometryModifiers.new` | - `LineStyleGeometryModifiers.remove` |
| --- | --- |
