# bpy.types.Texture

# Texture(ID)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`ID`](bpy.types.ID.html#bpy.types.ID)

Subclasses

- [BlendTexture(Texture)](bpy.types.BlendTexture.html)
- [CloudsTexture(Texture)](bpy.types.CloudsTexture.html)
- [DistortedNoiseTexture(Texture)](bpy.types.DistortedNoiseTexture.html)
- [ImageTexture(Texture)](bpy.types.ImageTexture.html)
- [MagicTexture(Texture)](bpy.types.MagicTexture.html)
- [MarbleTexture(Texture)](bpy.types.MarbleTexture.html)
- [MusgraveTexture(Texture)](bpy.types.MusgraveTexture.html)
- [NoiseTexture(Texture)](bpy.types.NoiseTexture.html)
- [StucciTexture(Texture)](bpy.types.StucciTexture.html)
- [VoronoiTexture(Texture)](bpy.types.VoronoiTexture.html)
- [WoodTexture(Texture)](bpy.types.WoodTexture.html)

`class bpy.types.Texture(ID)`

Texture data-block used by materials, lights, worlds and brushes

`animation_data`

Animation data for this data-block (readonly)

**Type:**

[`AnimData`](bpy.types.AnimData.html#bpy.types.AnimData) | None

`color_ramp`

(readonly)

**Type:**

[`ColorRamp`](bpy.types.ColorRamp.html#bpy.types.ColorRamp) | None

`contrast`

Adjust the contrast of the texture (in [0, 5], default 1.0)

**Type:**

float

`factor_blue`

(in [0, 2], default 1.0)

**Type:**

float

`factor_green`

(in [0, 2], default 1.0)

**Type:**

float

`factor_red`

(in [0, 2], default 1.0)

**Type:**

float

`intensity`

Adjust the brightness of the texture (in [0, 2], default 1.0)

**Type:**

float

`node_tree`

Node tree for node-based textures (readonly)

**Type:**

[`NodeTree`](bpy.types.NodeTree.html#bpy.types.NodeTree) | None

`saturation`

Adjust the saturation of colors in the texture (in [0, 2], default 1.0)

**Type:**

float

`type`

(default `'IMAGE'`)

**Type:**

Literal[[Texture Type Items](bpy_types_enum_items/texture_type_items.html#rna-enum-texture-type-items)]

`use_clamp`

Set negative texture RGB and intensity values to zero, for some uses like displacement this option can be disabled to get the full range (default False)

**Type:**

bool

`use_color_ramp`

Map the texture intensity to the color ramp. Note that the alpha value is used for image textures, enable “Calculate Alpha” for images without an alpha channel. (default False)

**Type:**

bool

`use_nodes`

Make this a node-based texture (default False)

**Type:**

bool

`use_preview_alpha`

Show Alpha in Preview Render (default False)

**Type:**

bool

`users_material`

Materials that use this texture

**Type:**

tuple[[`Material`](bpy.types.Material.html#bpy.types.Material), …]

> **Note:**

> Takes `O(len(bpy.data.materials) * len(material.texture_slots))` time.

(readonly)

`users_object_modifier`

Object modifiers that use this texture

**Type:**

tuple[[`Object`](bpy.types.Object.html#bpy.types.Object), …]

> **Note:**

> Takes `O(len(bpy.data.objects) * len(obj.modifiers))` time.

(readonly)

`evaluate(value)`

Evaluate the texture at the given coordinate and returns the result

**Parameters:**

**value** ([`mathutils.Vector`](mathutils.html#mathutils.Vector) | Sequence[float]) – The coordinates (x,y,z) of the texture, in case of a 3D texture, the z value is the slice of the texture that is evaluated. For 2D textures such as images, the z value is ignored., (array of 3 items, in [-inf, inf])

**Returns:**

The result of the texture where (x,y,z,w) are (red, green, blue, intensity). For grayscale textures, often intensity only will be used., (array of 4 items, in [-inf, inf])

**Return type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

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
- **default** ([*type*](#bpy.types.Texture.type)* | **None*) – The value to return when not found.

**Returns:**

The class or default when not found.

**Return type:**

[type](#bpy.types.Texture.type)

## Inherited Properties

| - `bpy_struct.id_data` - `ID.name` - `ID.name_full` - `ID.id_type` - `ID.session_uid` - `ID.deep_hash` - `ID.is_evaluated` - `ID.original` - `ID.users` - `ID.use_fake_user` - `ID.use_extra_user` - `ID.is_embedded_data` | - `ID.is_linked_packed` - `ID.is_missing` - `ID.is_runtime_data` - `ID.is_editable` - `ID.tag` - `ID.is_library_indirect` - `ID.library` - `ID.library_weak_reference` - `ID.asset_data` - `ID.override_library` - `ID.preview` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` | - `bpy_struct.type_recast` - `bpy_struct.values` - `ID.bl_system_properties_get` - `ID.rename` - `ID.evaluated_get` - `ID.copy` - `ID.asset_mark` - `ID.asset_clear` - `ID.asset_generate_preview` - `ID.override_create` - `ID.override_hierarchy_create` - `ID.user_clear` - `ID.user_remap` - `ID.make_local` - `ID.user_of_id` - `ID.animation_data_create` - `ID.animation_data_clear` - `ID.update_tag` - `ID.preview_ensure` - `ID.bl_rna_get_subclass` - `ID.bl_rna_get_subclass_py` |
| --- | --- |

## References

| - `bpy.context.texture` - `BlendData.textures` - `BlendDataTextures.new` - `BlendDataTextures.remove` - `Brush.mask_texture` - `Brush.texture` - `DisplaceModifier.texture` - `DynamicPaintSurface.init_texture` - `FieldSettings.texture` - `FluidFlowSettings.noise_texture` - `FreestyleLineStyle.active_texture` | - `NodeSocketTexture.default_value` - `NodeTreeInterfaceSocketTexture.default_value` - `ParticleSettings.active_texture` - `TextureNodeTexture.texture` - `TextureSlot.texture` - `VertexWeightEditModifier.mask_texture` - `VertexWeightMixModifier.mask_texture` - `VertexWeightProximityModifier.mask_texture` - `VolumeDisplaceModifier.texture` - `WarpModifier.texture` - `WaveModifier.texture` |
| --- | --- |
