# bpy.types.ObjectConstraints

# ObjectConstraints(bpy_prop_collection)

base class — [`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)

`class bpy.types.ObjectConstraints(bpy_prop_collection)`

Collection of object constraints

`active`

Active Object constraint

**Type:**

[`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint) | None

`new(type, *, name='')`

Add a new constraint to this object

**Parameters:**
- **type** (Literal[[Constraint Type Items](bpy_types_enum_items/constraint_type_items.html#rna-enum-constraint-type-items)]) – Constraint type to add
- **name** (*str*) – Name of the new constraint. If empty, the name of the constraint type is used (optional, never None)

**Returns:**

New constraint (never None)

**Return type:**

[`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint)

`remove(constraint)`

Remove a constraint from this object

**Parameters:**

**constraint** ([`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint)) – Removed constraint (never None)

`clear()`

Remove all constraint from this object

`move(from_index, to_index)`

Move a constraint to a different position

**Parameters:**
- **from_index** (*int*) – From Index, Index to move (in [-inf, inf])
- **to_index** (*int*) – To Index, Target index (in [-inf, inf])

`copy(constraint)`

Add a new constraint that is a copy of the given one

**Parameters:**

**constraint** ([`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint)) – Constraint to copy - may belong to a different object (never None)

**Returns:**

New constraint (never None)

**Return type:**

[`Constraint`](bpy.types.Constraint.html#bpy.types.Constraint)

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

| - `Object.constraints` |  |
| --- | --- |
