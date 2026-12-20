# bpy.types.LimitScaleConstraint

# LimitScaleConstraint(Constraint)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint)

`class bpy.types.LimitScaleConstraint(Constraint)`

Limit the scaling of the constrained object

`max_x`

Highest X value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`max_y`

Highest Y value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`max_z`

Highest Z value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`min_x`

Lowest X value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`min_y`

Lowest Y value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`min_z`

Lowest Z value to allow (in [-1000, 1000], default 0.0)

**Type:**

float

`use_max_x`

Use the maximum X value (default False)

**Type:**

bool

`use_max_y`

Use the maximum Y value (default False)

**Type:**

bool

`use_max_z`

Use the maximum Z value (default False)

**Type:**

bool

`use_min_x`

Use the minimum X value (default False)

**Type:**

bool

`use_min_y`

Use the minimum Y value (default False)

**Type:**

bool

`use_min_z`

Use the minimum Z value (default False)

**Type:**

bool

`use_transform_limit`

Transform tools are affected by this constraint as well (default False)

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

| - `bpy_struct.id_data` - `Constraint.name` - `Constraint.type` - `Constraint.is_override_data` - `Constraint.owner_space` - `Constraint.target_space` - `Constraint.space_object` - `Constraint.space_subtarget` | - `Constraint.mute` - `Constraint.enabled` - `Constraint.show_expanded` - `Constraint.is_valid` - `Constraint.active` - `Constraint.influence` - `Constraint.error_location` - `Constraint.error_rotation` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` | - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` - `Constraint.bl_rna_get_subclass` - `Constraint.bl_rna_get_subclass_py` |
| --- | --- |
