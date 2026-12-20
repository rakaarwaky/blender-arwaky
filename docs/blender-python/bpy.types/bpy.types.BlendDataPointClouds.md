# bpy.types.BlendDataPointClouds

# BlendDataPointClouds(bpy_prop_collection)

base class — [`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)

`class bpy.types.BlendDataPointClouds(bpy_prop_collection)`

Collection of point clouds

`new(name)`

Add a new point cloud to the main database

**Parameters:**

**name** (*str*) – New name for the data-block (never None)

**Returns:**

New point cloud data-block (never None)

**Return type:**

[`PointCloud`](bpy.types.PointCloud.html#bpy.types.PointCloud)

`remove(pointcloud, *, do_unlink=True, do_id_user=True, do_ui_user=True)`

Remove a point cloud from the current blendfile

**Parameters:**
- **pointcloud** ([`PointCloud`](bpy.types.PointCloud.html#bpy.types.PointCloud)) – Point cloud to remove (never None)
- **do_unlink** (*bool*) – Unlink all usages of this point cloud before deleting it (WARNING: will also delete objects instancing that point cloud data) (optional)
- **do_id_user** (*bool*) – Decrement user counter of all data-blocks used by this point cloud data (optional)
- **do_ui_user** (*bool*) – Make sure interface does not reference this point cloud data (optional)

`tag(value)`

tag

**Parameters:**

**value** (*bool*) – Value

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

| - `BlendData.pointclouds` |  |
| --- | --- |
