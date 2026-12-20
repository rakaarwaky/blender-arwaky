# bpy.ops.import_curve

# Import Curve Operators

`bpy.ops.import_curve.svg(*, filepath='', filter_glob='*.svg', directory='', files=())`

Load a SVG file

**Parameters:**
- **filepath** (*str*) – File Path, Filepath used for importing the file (optional, never None)
- **filter_glob** (*str*) – filter_glob, (optional, never None)
- **directory** (*str*) – directory, (optional, never None)
- **files** (*Sequence**[**dict**[**str**, **Any**]**]*) – File Path, (optional, [`bpy.types.OperatorFileListElement`](bpy.types.OperatorFileListElement.html#bpy.types.OperatorFileListElement) properties)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/io_curve_svg/__init__.py:61](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/io_curve_svg/__init__.py#L61)
