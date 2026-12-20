# bpy.ops.text_editor

# Text Editor Operators

`bpy.ops.text_editor.preset_add(*, name='', remove_name=False, remove_active=False)`

Add or remove a Text Editor Preset

**Parameters:**
- **name** (*str*) – Name, Name of the preset, used to make the path name (optional, never None)
- **remove_name** (*bool*) – remove_name, (optional)
- **remove_active** (*bool*) – remove_active, (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[startup/bl_operators/presets.py:119](https://projects.blender.org/blender/blender/src/branch/main/scripts/startup/bl_operators/presets.py#L119)
