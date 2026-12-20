# bpy.types.FunctionNode

# FunctionNode(NodeInternal)

base classes — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct), [`Node`](bpy.types.Node.html#bpy.types.Node), [`NodeInternal`](bpy.types.NodeInternal.html#bpy.types.NodeInternal)

Subclasses

- [FunctionNodeAlignEulerToVector(FunctionNode)](bpy.types.FunctionNodeAlignEulerToVector.html)
- [FunctionNodeAlignRotationToVector(FunctionNode)](bpy.types.FunctionNodeAlignRotationToVector.html)
- [FunctionNodeAxesToRotation(FunctionNode)](bpy.types.FunctionNodeAxesToRotation.html)
- [FunctionNodeAxisAngleToRotation(FunctionNode)](bpy.types.FunctionNodeAxisAngleToRotation.html)
- [FunctionNodeBitMath(FunctionNode)](bpy.types.FunctionNodeBitMath.html)
- [FunctionNodeBooleanMath(FunctionNode)](bpy.types.FunctionNodeBooleanMath.html)
- [FunctionNodeCombineColor(FunctionNode)](bpy.types.FunctionNodeCombineColor.html)
- [FunctionNodeCombineMatrix(FunctionNode)](bpy.types.FunctionNodeCombineMatrix.html)
- [FunctionNodeCombineTransform(FunctionNode)](bpy.types.FunctionNodeCombineTransform.html)
- [FunctionNodeCompare(FunctionNode)](bpy.types.FunctionNodeCompare.html)
- [FunctionNodeEulerToRotation(FunctionNode)](bpy.types.FunctionNodeEulerToRotation.html)
- [FunctionNodeFindInString(FunctionNode)](bpy.types.FunctionNodeFindInString.html)
- [FunctionNodeFloatToInt(FunctionNode)](bpy.types.FunctionNodeFloatToInt.html)
- [FunctionNodeFormatString(FunctionNode)](bpy.types.FunctionNodeFormatString.html)
- [FunctionNodeGetVectorComponent(FunctionNode)](bpy.types.FunctionNodeGetVectorComponent.html)
- [FunctionNodeHashValue(FunctionNode)](bpy.types.FunctionNodeHashValue.html)
- [FunctionNodeInputBool(FunctionNode)](bpy.types.FunctionNodeInputBool.html)
- [FunctionNodeInputColor(FunctionNode)](bpy.types.FunctionNodeInputColor.html)
- [FunctionNodeInputInt(FunctionNode)](bpy.types.FunctionNodeInputInt.html)
- [FunctionNodeInputIntVector(FunctionNode)](bpy.types.FunctionNodeInputIntVector.html)
- [FunctionNodeInputMenu(FunctionNode)](bpy.types.FunctionNodeInputMenu.html)
- [FunctionNodeInputRotation(FunctionNode)](bpy.types.FunctionNodeInputRotation.html)
- [FunctionNodeInputSpecialCharacters(FunctionNode)](bpy.types.FunctionNodeInputSpecialCharacters.html)
- [FunctionNodeInputString(FunctionNode)](bpy.types.FunctionNodeInputString.html)
- [FunctionNodeInputVector(FunctionNode)](bpy.types.FunctionNodeInputVector.html)
- [FunctionNodeIntegerMath(FunctionNode)](bpy.types.FunctionNodeIntegerMath.html)
- [FunctionNodeInvertMatrix(FunctionNode)](bpy.types.FunctionNodeInvertMatrix.html)
- [FunctionNodeInvertRotation(FunctionNode)](bpy.types.FunctionNodeInvertRotation.html)
- [FunctionNodeMatchString(FunctionNode)](bpy.types.FunctionNodeMatchString.html)
- [FunctionNodeMatrixDeterminant(FunctionNode)](bpy.types.FunctionNodeMatrixDeterminant.html)
- [FunctionNodeMatrixMultiply(FunctionNode)](bpy.types.FunctionNodeMatrixMultiply.html)
- [FunctionNodeMatrixSVD(FunctionNode)](bpy.types.FunctionNodeMatrixSVD.html)
- [FunctionNodeProjectPoint(FunctionNode)](bpy.types.FunctionNodeProjectPoint.html)
- [FunctionNodeQuaternionToRotation(FunctionNode)](bpy.types.FunctionNodeQuaternionToRotation.html)
- [FunctionNodeRandomValue(FunctionNode)](bpy.types.FunctionNodeRandomValue.html)
- [FunctionNodeReplaceString(FunctionNode)](bpy.types.FunctionNodeReplaceString.html)
- [FunctionNodeReverseString(FunctionNode)](bpy.types.FunctionNodeReverseString.html)
- [FunctionNodeRotateEuler(FunctionNode)](bpy.types.FunctionNodeRotateEuler.html)
- [FunctionNodeRotateRotation(FunctionNode)](bpy.types.FunctionNodeRotateRotation.html)
- [FunctionNodeRotateVector(FunctionNode)](bpy.types.FunctionNodeRotateVector.html)
- [FunctionNodeRotationToAxisAngle(FunctionNode)](bpy.types.FunctionNodeRotationToAxisAngle.html)
- [FunctionNodeRotationToEuler(FunctionNode)](bpy.types.FunctionNodeRotationToEuler.html)
- [FunctionNodeRotationToQuaternion(FunctionNode)](bpy.types.FunctionNodeRotationToQuaternion.html)
- [FunctionNodeSeparateColor(FunctionNode)](bpy.types.FunctionNodeSeparateColor.html)
- [FunctionNodeSeparateMatrix(FunctionNode)](bpy.types.FunctionNodeSeparateMatrix.html)
- [FunctionNodeSeparateTransform(FunctionNode)](bpy.types.FunctionNodeSeparateTransform.html)
- [FunctionNodeSetStringCase(FunctionNode)](bpy.types.FunctionNodeSetStringCase.html)
- [FunctionNodeSliceString(FunctionNode)](bpy.types.FunctionNodeSliceString.html)
- [FunctionNodeSplitString(FunctionNode)](bpy.types.FunctionNodeSplitString.html)
- [FunctionNodeStringLength(FunctionNode)](bpy.types.FunctionNodeStringLength.html)
- [FunctionNodeStringToValue(FunctionNode)](bpy.types.FunctionNodeStringToValue.html)
- [FunctionNodeTransformDirection(FunctionNode)](bpy.types.FunctionNodeTransformDirection.html)
- [FunctionNodeTransformPoint(FunctionNode)](bpy.types.FunctionNodeTransformPoint.html)
- [FunctionNodeTransposeMatrix(FunctionNode)](bpy.types.FunctionNodeTransposeMatrix.html)
- [FunctionNodeTrimString(FunctionNode)](bpy.types.FunctionNodeTrimString.html)
- [FunctionNodeValueToString(FunctionNode)](bpy.types.FunctionNodeValueToString.html)

`class bpy.types.FunctionNode(NodeInternal)`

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

| - `bpy_struct.id_data` - `Node.type` - `Node.location` - `Node.location_absolute` - `Node.width` - `Node.height` - `Node.dimensions` - `Node.name` - `Node.label` - `Node.inputs` - `Node.outputs` - `Node.panel_states` - `Node.internal_links` - `Node.parent` - `Node.warning_propagation` - `Node.use_custom_color` - `Node.color` - `Node.color_tag` | - `Node.select` - `Node.show_options` - `Node.show_preview` - `Node.hide` - `Node.mute` - `Node.show_texture` - `Node.bl_idname` - `Node.bl_label` - `Node.bl_description` - `Node.bl_icon` - `Node.bl_static_type` - `Node.bl_width_default` - `Node.bl_width_min` - `Node.bl_width_max` - `Node.bl_height_default` - `Node.bl_height_min` - `Node.bl_height_max` |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` - `Node.bl_system_properties_get` | - `Node.socket_value_update` - `Node.is_registered_node_type` - `Node.poll` - `Node.poll_instance` - `Node.update` - `Node.insert_link` - `Node.init` - `Node.copy` - `Node.free` - `Node.draw_buttons` - `Node.draw_buttons_ext` - `Node.draw_label` - `Node.debug_zone_body_lazy_function_graph` - `Node.debug_zone_lazy_function_graph` - `Node.poll` - `Node.bl_rna_get_subclass` - `Node.bl_rna_get_subclass_py` - `NodeInternal.poll` - `NodeInternal.poll_instance` - `NodeInternal.update` - `NodeInternal.draw_buttons` - `NodeInternal.draw_buttons_ext` - `NodeInternal.bl_rna_get_subclass` - `NodeInternal.bl_rna_get_subclass_py` |
| --- | --- |
