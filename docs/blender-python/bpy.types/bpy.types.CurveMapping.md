# bpy.types.CurveMapping

# CurveMapping(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.CurveMapping(bpy_struct)`

Curve mapping to map color, vector and scalar values to other values using a user defined curve

`black_level`

For RGB curves, the color that black is mapped to (array of 3 items, in [-inf, inf], default (0.0, 0.0, 0.0))

**Type:**

[`mathutils.Color`](mathutils.html#mathutils.Color)

`clip_max_x`

(in [-100, 100], default 0.0)

**Type:**

float

`clip_max_y`

(in [-100, 100], default 0.0)

**Type:**

float

`clip_min_x`

(in [-100, 100], default 0.0)

**Type:**

float

`clip_min_y`

(in [-100, 100], default 0.0)

**Type:**

float

`curves`

(default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`CurveMap`](bpy.types.CurveMap.html#bpy.types.CurveMap)]

`extend`

Extrapolate the curve or extend it horizontally (default `'HORIZONTAL'`)

**Type:**

Literal[‘HORIZONTAL’, ‘EXTRAPOLATED’]

`tone`

Tone of the curve (default `'STANDARD'`)

- `STANDARD` Standard – Combined curve is applied to each channel individually, which may result in a change of hue.
- `FILMLIKE` Filmlike – Keeps the hue constant.

**Type:**

Literal[‘STANDARD’, ‘FILMLIKE’]

`use_clip`

Force the curve view to fit a defined boundary (default False)

**Type:**

bool

`white_level`

For RGB curves, the color that white is mapped to (array of 3 items, in [-inf, inf], default (0.0, 0.0, 0.0))

**Type:**

[`mathutils.Color`](mathutils.html#mathutils.Color)

`update()`

Update curve mapping after making changes

`reset_view()`

Reset the curve mapping grid to its clipping size

`initialize()`

Initialize curve

`evaluate(curve, position)`

Evaluate curve at given location

**Parameters:**
- **curve** ([`CurveMap`](bpy.types.CurveMap.html#bpy.types.CurveMap)) – curve, Curve to evaluate (never None)
- **position** (*float*) – Position, Position to evaluate curve at (in [-inf, inf])

**Returns:**

Value, Value of curve at given location (in [-inf, inf])

**Return type:**

float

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

| - `Brush.curve_auto_smooth` - `Brush.curve_distance_falloff` - `Brush.curve_hardness` - `Brush.curve_jitter` - `Brush.curve_random_hue` - `Brush.curve_random_saturation` - `Brush.curve_random_value` - `Brush.curve_size` - `Brush.curve_spacing` - `Brush.curve_strength` - `BrushCurvesSculptSettings.curve_parameter_falloff` - `BrushGpencilSettings.curve_jitter` - `BrushGpencilSettings.curve_random_hue` - `BrushGpencilSettings.curve_random_pressure` - `BrushGpencilSettings.curve_random_saturation` - `BrushGpencilSettings.curve_random_strength` - `BrushGpencilSettings.curve_random_uv` - `BrushGpencilSettings.curve_random_value` - `BrushGpencilSettings.curve_sensitivity` - `BrushGpencilSettings.curve_strength` - `ColorManagedViewSettings.curve_mapping` - `CompositorNodeCurveRGB.mapping` - `CompositorNodeHueCorrect.mapping` - `CompositorNodeTime.curve` - `CurvesModifier.curve_mapping` - `EQCurveMappingData.curve_mapping` - `GPencilInterpolateSettings.interpolation_curve` - `GPencilSculptSettings.multiframe_falloff_curve` - `GPencilSculptSettings.thickness_primitive_curve` - `GreasePencilColorModifier.custom_curve` - `GreasePencilHookModifier.custom_curve` - `GreasePencilNoiseModifier.custom_curve` - `GreasePencilOpacityModifier.custom_curve` - `GreasePencilSmoothModifier.custom_curve` - `GreasePencilThickModifierData.custom_curve` | - `GreasePencilTintModifier.custom_curve` - `HookModifier.falloff_curve` - `HueCorrectModifier.curve_mapping` - `LineStyleAlphaModifier_AlongStroke.curve` - `LineStyleAlphaModifier_CreaseAngle.curve` - `LineStyleAlphaModifier_Curvature_3D.curve` - `LineStyleAlphaModifier_DistanceFromCamera.curve` - `LineStyleAlphaModifier_DistanceFromObject.curve` - `LineStyleAlphaModifier_Material.curve` - `LineStyleAlphaModifier_Noise.curve` - `LineStyleAlphaModifier_Tangent.curve` - `LineStyleThicknessModifier_AlongStroke.curve` - `LineStyleThicknessModifier_CreaseAngle.curve` - `LineStyleThicknessModifier_Curvature_3D.curve` - `LineStyleThicknessModifier_DistanceFromCamera.curve` - `LineStyleThicknessModifier_DistanceFromObject.curve` - `LineStyleThicknessModifier_Material.curve` - `LineStyleThicknessModifier_Tangent.curve` - `MeshAutomaskingSettings.cavity_curve` - `MeshAutomaskingSettings.cavity_curve_op` - `Paint.cavity_curve` - `ParticleBrush.curve` - `ParticleSettings.clump_curve` - `ParticleSettings.roughness_curve` - `ParticleSettings.twist_curve` - `RenderSettings.motion_blur_shutter_curve` - `ShaderNodeFloatCurve.mapping` - `ShaderNodeRGBCurve.mapping` - `ShaderNodeVectorCurve.mapping` - `TextureNodeCurveRGB.mapping` - `TextureNodeCurveTime.curve` - `UvSculpt.curve_distance_falloff` - `VertexWeightEditModifier.map_curve` - `VertexWeightProximityModifier.map_curve` - `WarpModifier.falloff_curve` |
| --- | --- |
