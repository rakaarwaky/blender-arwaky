# bpy.types.GreasePencil

# GreasePencil(ID)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`ID`](bpy.types.ID.html#bpy.types.ID)

`class bpy.types.GreasePencil(ID)`

Grease Pencil data-block

`after_color`

Base color for ghosts after the active frame (array of 3 items, in [0, 1], default (0.12549, 0.082353, 0.529412))

**Type:**

[`mathutils.Color`](mathutils.html#mathutils.Color)

`animation_data`

Animation data for this data-block (readonly)

**Type:**

[`AnimData`](bpy.types.AnimData.html#bpy.types.AnimData) | None

`attributes`

Geometry attributes (default None, readonly)

**Type:**

[`AttributeGroupGreasePencil`](bpy.types.AttributeGroupGreasePencil.html#bpy.types.AttributeGroupGreasePencil)[[`Attribute`](bpy.types.Attribute.html#bpy.types.Attribute)]

`before_color`

Base color for ghosts before the active frame (array of 3 items, in [0, 1], default (0.145098, 0.419608, 0.137255))

**Type:**

[`mathutils.Color`](mathutils.html#mathutils.Color)

`color_attributes`

Geometry color attributes (default None, readonly)

**Type:**

[`AttributeGroupGreasePencil`](bpy.types.AttributeGroupGreasePencil.html#bpy.types.AttributeGroupGreasePencil)[[`Attribute`](bpy.types.Attribute.html#bpy.types.Attribute)]

`ghost_after_range`

Maximum number of frames to show after current frame (0 = don’t show any frames after current) (in [0, 120], default 1)

**Type:**

int

`ghost_before_range`

Maximum number of frames to show before current frame (0 = don’t show any frames before current) (in [0, 120], default 1)

**Type:**

int

`layer_groups`

Grease Pencil layer groups (default None, readonly)

**Type:**

[`GreasePencilv3LayerGroup`](bpy.types.GreasePencilv3LayerGroup.html#bpy.types.GreasePencilv3LayerGroup)[[`GreasePencilLayerGroup`](bpy.types.GreasePencilLayerGroup.html#bpy.types.GreasePencilLayerGroup)]

`layers`

Grease Pencil layers (default None, readonly)

**Type:**

[`GreasePencilv3Layers`](bpy.types.GreasePencilv3Layers.html#bpy.types.GreasePencilv3Layers)[[`GreasePencilLayer`](bpy.types.GreasePencilLayer.html#bpy.types.GreasePencilLayer)]

`materials`

(default None, readonly)

**Type:**

[`IDMaterials`](bpy.types.IDMaterials.html#bpy.types.IDMaterials)[[`Material`](bpy.types.Material.html#bpy.types.Material)]

`onion_factor`

Change fade opacity of displayed onion frames (in [0, 1], default 0.5)

**Type:**

float

`onion_keyframe_type`

Type of keyframe (for filtering) (default `'ALL'`)

- `ALL` All – Include all Keyframe types.
- `KEYFRAME` Keyframe – Normal keyframe, e.g. for key poses.
- `BREAKDOWN` Breakdown – A breakdown pose, e.g. for transitions between key poses.
- `MOVING_HOLD` Moving Hold – A keyframe that is part of a moving hold.
- `EXTREME` Extreme – An ‘extreme’ pose, or some other purpose as needed.
- `JITTER` Jitter – A filler or baked keyframe for keying on ones, or some other purpose as needed.
- `GENERATED` Generated – A key generated automatically by a tool, not manually created.

**Type:**

Literal[‘ALL’, ‘KEYFRAME’, ‘BREAKDOWN’, ‘MOVING_HOLD’, ‘EXTREME’, ‘JITTER’, ‘GENERATED’]

`onion_mode`

Mode to display frames (default `'ABSOLUTE'`)

- `ABSOLUTE` Frames – Frames in absolute range of the scene frame.
- `RELATIVE` Keyframes – Frames in relative range of the Grease Pencil keyframes.
- `SELECTED` Selected – Only selected keyframes.

**Type:**

Literal[‘ABSOLUTE’, ‘RELATIVE’, ‘SELECTED’]

`root_nodes`

The root nodes of the layer tree. Ordered by stack order, meaning the first node is the bottom most node in the layer tree. (default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`GreasePencilTreeNode`](bpy.types.GreasePencilTreeNode.html#bpy.types.GreasePencilTreeNode)]

`stroke_depth_order`

Defines how the strokes are ordered in 3D space (for objects not displayed ‘In Front’) (default `'2D'`)

**Type:**

Literal[[Stroke Depth Order Items](bpy_types_enum_items/stroke_depth_order_items.html#rna-enum-stroke-depth-order-items)]

`use_autolock_layers`

Automatically lock all layers except the active one to avoid accidental changes (default False)

**Type:**

bool

`use_ghost_custom_colors`

Use custom colors for ghost frames (default False)

**Type:**

bool

`use_onion_fade`

Display onion keyframes with a fade in color transparency (default False)

**Type:**

bool

`use_onion_loop`

Display onion keyframes for looping animations (default False)

**Type:**

bool

`unit_test_compare(*, grease_pencil=None, threshold=7.1526e-06)`

unit_test_compare

**Parameters:**
- **grease_pencil** ([`GreasePencil`](#bpy.types.GreasePencil) | None) – Grease Pencil to compare to (optional)
- **threshold** (*float*) – Threshold, Comparison tolerance threshold (in [0, inf], optional)

**Returns:**

Return value, String description of result of comparison (never None)

**Return type:**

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

| - `bpy_struct.id_data` - `ID.name` - `ID.name_full` - `ID.id_type` - `ID.session_uid` - `ID.deep_hash` - `ID.is_evaluated` - `ID.original` - `ID.users` - `ID.use_fake_user` - `ID.use_extra_user` - `ID.is_embedded_data` | - `ID.is_linked_packed` - `ID.is_missing` - `ID.is_runtime_data` - `ID.is_editable` - `ID.tag` - `ID.is_library_indirect` - `ID.library` - `ID.library_weak_reference` - `ID.asset_data` - `ID.override_library` - `ID.preview` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` | - `bpy_struct.type_recast` - `bpy_struct.values` - `ID.bl_system_properties_get` - `ID.rename` - `ID.evaluated_get` - `ID.copy` - `ID.asset_mark` - `ID.asset_clear` - `ID.asset_generate_preview` - `ID.override_create` - `ID.override_hierarchy_create` - `ID.user_clear` - `ID.user_remap` - `ID.make_local` - `ID.user_of_id` - `ID.animation_data_create` - `ID.animation_data_clear` - `ID.update_tag` - `ID.preview_ensure` - `ID.bl_rna_get_subclass` - `ID.bl_rna_get_subclass_py` |
| --- | --- |

## References

| - `bpy.context.annotation_data` - `bpy.context.gpencil` - `bpy.context.grease_pencil` - `BlendData.grease_pencils` | - `BlendDataGreasePencilsV3.new` - `BlendDataGreasePencilsV3.remove` - `GreasePencil.unit_test_compare` |
| --- | --- |
