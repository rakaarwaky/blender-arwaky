# bpy.types.bpy_prop_collection_idprop

# bpy_prop_collection_idprop

base classes — [`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)

`class bpy.types.bpy_prop_collection_idprop(bpy_prop_collection)`

built-in class used for user defined collections.

`add()`

This is a function to add a new item to a collection.

**Returns:**

A newly created item.

**Return type:**

Any

`clear()`

This is a function to remove all items from a collection.

`move(src_index, dst_index)`

This is a function to move an item in a collection.

**Parameters:**
- **src_index** (*int*) – Source item index.
- **dst_index** (*int*) – Destination item index.

`remove(index)`

This is a function to remove an item from a collection.

**Parameters:**

**index** (*int*) – Index of the item to be removed.
