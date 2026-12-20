# bpy.types.RegionView3D

# RegionView3D(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

`class bpy.types.RegionView3D(bpy_struct)`

3D View region data

`clip_planes`

(multi-dimensional array of 6 * 4 items, in [-inf, inf], default ((0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)))

**Type:**

[`bpy_prop_array`](bpy.types.bpy_prop_array.html#bpy.types.bpy_prop_array)[[`bpy_prop_array`](bpy.types.bpy_prop_array.html#bpy.types.bpy_prop_array)[float]]

`is_orthographic_side_view`

Whether the current view is aligned to an axis (does not check whether the view is orthographic, use “is_perspective” for that). Setting this will rotate the view to the closest axis (default False)

**Type:**

bool

`is_perspective`

(default False)

**Type:**

bool

`lock_rotation`

Lock view rotation of side views to Top/Front/Right (default False)

**Type:**

bool

`pause_render`

Pause the rendered viewport (default False)

**Type:**

bool

`perspective_matrix`

Current perspective matrix (`window_matrix * view_matrix`) (multi-dimensional array of 4 * 4 items, in [-inf, inf], default ((0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)), readonly)

**Type:**

[`mathutils.Matrix`](mathutils.html#mathutils.Matrix)

`show_sync_view`

Sync view position between side views (default False)

**Type:**

bool

`support_pause_render`

The render engine currently rendering this viewport can be paused and resumed (default False, readonly)

**Type:**

bool

`use_box_clip`

Clip view contents based on what is visible in other side views (default False)

**Type:**

bool

`use_clip_planes`

(default False)

**Type:**

bool

`use_view_flip_x`

Flip view horizontally (default False)

**Type:**

bool

`view_camera_offset`

View shift in camera view (array of 2 items, in [-inf, inf], default (0.0, 0.0))

**Type:**

[`bpy_prop_array`](bpy.types.bpy_prop_array.html#bpy.types.bpy_prop_array)[float]

`view_camera_roll`

Roll angle in camera view (in [-3.14159, 3.14159], default 0.0)

**Type:**

float

`view_camera_zoom`

Zoom factor in camera view (in [-30, 600], default 0.0)

**Type:**

float

`view_distance`

Distance to the view location (in [0, inf], default 0.0)

**Type:**

float

`view_location`

View pivot location (array of 3 items, in [-inf, inf], default (0.0, 0.0, 0.0))

**Type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

`view_matrix`

Current view matrix (multi-dimensional array of 4 * 4 items, in [-inf, inf], default ((0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)))

**Type:**

[`mathutils.Matrix`](mathutils.html#mathutils.Matrix)

`view_perspective`

View Perspective (default `'ORTHO'`)

**Type:**

Literal[‘PERSP’, ‘ORTHO’, ‘CAMERA’]

`view_rotation`

Rotation in quaternions (keep normalized) (array of 4 items, in [-inf, inf], default (0.0, 0.0, 0.0, 0.0))

**Type:**

[`mathutils.Quaternion`](mathutils.html#mathutils.Quaternion)

`window_matrix`

Current window matrix (multi-dimensional array of 4 * 4 items, in [-inf, inf], default ((0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)), readonly)

**Type:**

[`mathutils.Matrix`](mathutils.html#mathutils.Matrix)

`update()`

Recalculate the view matrices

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

| - `Context.region_data` - `SpaceView3D.region_3d` | - `SpaceView3D.region_quadviews` |
| --- | --- |
