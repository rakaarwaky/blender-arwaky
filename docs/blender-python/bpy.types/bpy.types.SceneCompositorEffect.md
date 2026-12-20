# bpy.types.SceneCompositorEffect

# SceneCompositorEffect(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.SceneCompositorEffect(bpy_struct)`

Compositor effect for scene

`enable_for_preview`

Use effect during preview (default False)

**Type:**

bool

`enable_for_render`

Use effect during render (default False)

**Type:**

bool

`is_active`

This effect is active (default False)

**Type:**

bool

`name`

(default “”, never None)

**Type:**

str

`node_group`

Node group that controls what this effect does

**Type:**

[`NodeTree`](bpy.types.NodeTree.html#bpy.types.NodeTree) | None

`properties`

(readonly)

**Type:**

[`SceneCompositorEffectProperties`](bpy.types.SceneCompositorEffectProperties.html#bpy.types.SceneCompositorEffectProperties) | None

`show_expanded`

Show effect expanded (default False)

**Type:**

bool

`show_node_group_selector`

(default False)

**Type:**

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

| - `Scene.compositor_effects` - `SceneCompositorEffects.active` | - `SceneCompositorEffects.new` - `SceneCompositorEffects.remove` |
| --- | --- |
