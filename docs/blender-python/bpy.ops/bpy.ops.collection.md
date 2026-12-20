# bpy.ops.collection

# Collection Operators

`bpy.ops.collection.create(*, name='')`

Create an object collection from selected objects

**Parameters:**

**name** (*str*) – Name, Name of the new collection (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.export_all()`

Invoke all configured exporters on this collection

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.exporter_add(*, name='')`

Add exporter to the exporter list

**Parameters:**

**name** (*str*) – Name, FileHandler idname (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.exporter_export(*, index=0)`

Invoke the export operation

**Parameters:**

**index** (*int*) – Index, Exporter index (in [0, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.exporter_move(*, direction='UP')`

Move exporter up or down in the exporter list

**Parameters:**

**direction** (*Literal**[**'UP'**, **'DOWN'**]*) – Direction, Direction to move the active exporter (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.exporter_remove(*, index=0)`

Remove exporter from the exporter list

**Parameters:**

**index** (*int*) – Index, Exporter index (in [0, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_add(*, name='', filepath='', filter_glob='', relative_path=True)`

Add Importer

**Parameters:**
- **name** (*str*) – Name, FileHandler idname (optional, never None)
- **filepath** (*str*) – Filepath, Filepath for the collection import (optional, never None)
- **filter_glob** (*str*) – File Extension, ‘Glob’ file type extension(s), as defined by the selected file handler (optional, never None)
- **relative_path** (*bool*) – Relative Path, Select the file relative to the blend file (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_clear()`

Clear the importer data

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_import()`

Invoke the import operation

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_make_local()`

Make the importer data local

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_reload(*, COLLECTION_OT_importer_clear={}, COLLECTION_OT_importer_import={})`

Clear and reload the importer data

**Parameters:**
- **COLLECTION_OT_importer_clear** (*dict**[**str**, **Any**]*) – Clear Importer, Clear the importer data (optional, [`bpy.ops.collection.importer_clear()`](#bpy.ops.collection.importer_clear) keyword arguments)
- **COLLECTION_OT_importer_import** (*dict**[**str**, **Any**]*) – Import, Invoke the import operation (optional, [`bpy.ops.collection.importer_import()`](#bpy.ops.collection.importer_import) keyword arguments)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.importer_remove()`

Remove Collection Importer and delete its imported data

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.objects_add_active(*, collection='')`

Add selected objects to one of the collections the active-object is part of. Optionally add to “All Collections” to ensure selected objects are included in the same collections as the active object

**Parameters:**

**collection** (*str*) – Collection, The collection to add other selected objects to (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.objects_remove(*, collection='')`

Remove selected objects from a collection

**Parameters:**

**collection** (*str*) – Collection, The collection to remove this object from (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.objects_remove_active(*, collection='')`

Remove the object from an object collection that contains the active object

**Parameters:**

**collection** (*str*) – Collection, The collection to remove other selected objects from (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.collection.objects_remove_all()`

Remove selected objects from all collections

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]
