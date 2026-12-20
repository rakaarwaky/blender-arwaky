# bpy.types.Node

# Node(bpy_struct)

base class — [`bpy_struct`](bpy.types.bpy_struct.html#bpy.types.bpy_struct)

Subclasses

- [NodeCustomGroup(Node)](bpy.types.NodeCustomGroup.html)
- [NodeInternal(Node)](bpy.types.NodeInternal.html)

`class bpy.types.Node(bpy_struct)`

Node in a node tree

`bl_description`

(default “”, never None)

**Type:**

str

`bl_height_default`

Default height of the node when it is created (mostly unused, see Height) (in [0, inf], default 0.0)

**Type:**

float

`bl_height_max`

When changing the node’s size, it can have at most this height (mostly unused, see Height) (in [0, inf], default 0.0)

**Type:**

float

`bl_height_min`

When changing the node’s size, it has at least this height (mostly unused, see Height) (in [0, inf], default 0.0)

**Type:**

float

`bl_icon`

The node icon (default `'NODE'`)

**Type:**

Literal[[Icon Items](bpy_types_enum_items/icon_items.html#rna-enum-icon-items)]

`bl_idname`

(default “”, never None)

**Type:**

str

`bl_label`

The node label (default “”, never None)

**Type:**

str

`bl_static_type`

Legacy unique node type identifier, redundant with bl_idname property (default “”, readonly, never None)

**Type:**

str

`bl_width_default`

Default width of the node when it is created (in [0, inf], default 0.0)

**Type:**

float

`bl_width_max`

When changing the node’s size, it can have at most this width (in [0, inf], default 0.0)

**Type:**

float

`bl_width_min`

When changing the node’s size, it has at least this width (in [0, inf], default 0.0)

**Type:**

float

`color`

Custom color of the node body (array of 3 items, in [0, 1], default (0.0, 0.0, 0.0))

**Type:**

[`mathutils.Color`](mathutils.html#mathutils.Color)

`color_tag`

Node header color tag (default `'NONE'`, readonly)

- `NONE` None – Default color tag for new nodes and node groups.
- `ATTRIBUTE` Attribute.
- `COLOR` Color.
- `CONVERTER` Converter.
- `DISTORT` Distort.
- `FILTER` Filter.
- `GEOMETRY` Geometry.
- `INPUT` Input.
- `MATTE` Matte.
- `OUTPUT` Output.
- `SCRIPT` Script.
- `SHADER` Shader.
- `TEXTURE` Texture.
- `VECTOR` Vector.
- `PATTERN` Pattern.
- `INTERFACE` Interface.
- `GROUP` Group.

**Type:**

Literal[‘NONE’, ‘ATTRIBUTE’, ‘COLOR’, ‘CONVERTER’, ‘DISTORT’, ‘FILTER’, ‘GEOMETRY’, ‘INPUT’, ‘MATTE’, ‘OUTPUT’, ‘SCRIPT’, ‘SHADER’, ‘TEXTURE’, ‘VECTOR’, ‘PATTERN’, ‘INTERFACE’, ‘GROUP’]

`dimensions`

Absolute bounding box dimensions of the node after it was displayed (array of 2 items, in [-inf, inf], default (0.0, 0.0), readonly)

**Type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

`height`

Height of the node. This property holds true data only under certain circumstances, e.g. for a Frame node after the node graph was displayed. For most types of nodes, the displayed height is based on the node’s contents and not reflected in this property. (in [-inf, inf], default 0.0)

**Type:**

float

`hide`

Node collapsed state (default False)

**Type:**

bool

`inputs`

(default None, readonly)

**Type:**

[`NodeInputs`](bpy.types.NodeInputs.html#bpy.types.NodeInputs)[[`NodeSocket`](bpy.types.NodeSocket.html#bpy.types.NodeSocket)]

`internal_links`

Internal input-to-output connections for muting (default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`NodeInternalLink`](bpy.types.NodeInternalLink.html#bpy.types.NodeInternalLink)]

`label`

Optional custom node label (default “”, never None)

**Type:**

str

`location`

Location of the node within its parent frame (array of 2 items, in [-1e+06, 1e+06], default (0.0, 0.0))

**Type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

`location_absolute`

Location of the node in the entire canvas (array of 2 items, in [-1e+06, 1e+06], default (0.0, 0.0))

**Type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

`mute`

(default False)

**Type:**

bool

`name`

Unique node identifier (default “”, never None)

**Type:**

str

`outputs`

(default None, readonly)

**Type:**

[`NodeOutputs`](bpy.types.NodeOutputs.html#bpy.types.NodeOutputs)[[`NodeSocket`](bpy.types.NodeSocket.html#bpy.types.NodeSocket)]

`panel_states`

Expansion state of each panel in the node (default None, readonly)

**Type:**

[`bpy_prop_collection`](bpy.types.bpy_prop_collection.html#bpy.types.bpy_prop_collection)[[`NodePanelState`](bpy.types.NodePanelState.html#bpy.types.NodePanelState)]

`parent`

Parent this node is attached to, e.g. a Frame node

**Type:**

[`Node`](#bpy.types.Node) | None

`select`

Node selection state (default False)

**Type:**

bool

`show_options`

Whether the node options are visible, e.g. the selected data-block of a node group node (default False)

**Type:**

bool

`show_preview`

(default False)

**Type:**

bool

`show_texture`

Display node in viewport textured shading mode (default False)

**Type:**

bool

`type`

Legacy unique node type identifier, redundant with bl_idname property (default “”, readonly, never None)

**Type:**

str

`use_custom_color`

Use custom color for the node (default False)

**Type:**

bool

`warning_propagation`

The kinds of messages that should be propagated from this node to the parent group node (default `'ALL'`)

- `ALL` All Messages – Propagate every info, error, and warning message upstream.
- `ERRORS_AND_WARNINGS` Errors and Warnings – Propagate only error and warning messages upstream.
- `ERRORS` Errors – Propagate only error messages upstream.
- `NONE` None – Do not propagate any messages upstream.

**Type:**

Literal[‘ALL’, ‘ERRORS_AND_WARNINGS’, ‘ERRORS’, ‘NONE’]

`width`

Width of the node (in [-inf, inf], default 0.0)

**Type:**

float

`bl_system_properties_get(*, do_create=False)`

DEBUG ONLY. Internal access to runtime-defined RNA data storage, intended solely for testing and debugging purposes. Do not access it in regular scripting work, and in particular, do not assume that it contains writable data

**Parameters:**

**do_create** (*bool*) – Ensure that system properties are created if they do not exist yet (optional)

**Returns:**

The system properties root container, or None if there are no system properties stored in this data yet, and its creation was not requested

**Return type:**

[`PropertyGroup`](bpy.types.PropertyGroup.html#bpy.types.PropertyGroup) | None

`socket_value_update(context)`

Update after property changes

**Parameters:**

**context** ([`Context`](bpy.types.Context.html#bpy.types.Context)) – (never None)

`classmethod is_registered_node_type()`

True if a registered node type

**Returns:**

Result

**Return type:**

bool

`classmethod poll(node_tree)`

If non-null output is returned, the node type can be added to the tree

**Parameters:**

**node_tree** ([`NodeTree`](bpy.types.NodeTree.html#bpy.types.NodeTree) | None) – Node Tree

**Return type:**

bool

`poll_instance(node_tree)`

If non-null output is returned, the node can be added to the tree

**Parameters:**

**node_tree** ([`NodeTree`](bpy.types.NodeTree.html#bpy.types.NodeTree) | None) – Node Tree

**Return type:**

bool

`update()`

Update on node graph topology changes (adding or removing nodes and links)

`insert_link(link)`

Handle creation of a link to or from the node

**Parameters:**

**link** ([`NodeLink`](bpy.types.NodeLink.html#bpy.types.NodeLink)) – Link, Node link that will be inserted (never None)

`init(context)`

Initialize a new instance of this node

**Parameters:**

**context** ([`Context`](bpy.types.Context.html#bpy.types.Context)) – (never None)

`copy(node)`

Initialize a new instance of this node from an existing node

**Parameters:**

**node** ([`Node`](#bpy.types.Node)) – Node, Existing node to copy (never None)

`free()`

Clean up node on removal

`draw_buttons(context, layout)`

Draw node buttons

**Parameters:**
- **context** ([`Context`](bpy.types.Context.html#bpy.types.Context)) – (never None)
- **layout** ([`UILayout`](bpy.types.UILayout.html#bpy.types.UILayout)) – Layout, Layout in the UI (never None)

`draw_buttons_ext(context, layout)`

Draw node buttons in the sidebar

**Parameters:**
- **context** ([`Context`](bpy.types.Context.html#bpy.types.Context)) – (never None)
- **layout** ([`UILayout`](bpy.types.UILayout.html#bpy.types.UILayout)) – Layout, Layout in the UI (never None)

`draw_label()`

Returns a dynamic label string

**Returns:**

Label, (never None)

**Return type:**

str

`debug_zone_body_lazy_function_graph()`

Get the internal lazy-function graph for the body of this zone

**Returns:**

Dot Graph, Graph in dot format

**Return type:**

str

`debug_zone_lazy_function_graph()`

Get the internal lazy-function graph for this zone

**Returns:**

Dot Graph, Graph in dot format

**Return type:**

str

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
- **default** ([*type*](#bpy.types.Node.type)* | **None*) – The value to return when not found.

**Returns:**

The class or default when not found.

**Return type:**

[type](#bpy.types.Node.type)

## Inherited Properties

| - `bpy_struct.id_data` |  |
| --- | --- |

## Inherited Functions

| - `bpy_struct.as_pointer` - `bpy_struct.driver_add` - `bpy_struct.driver_remove` - `bpy_struct.get` - `bpy_struct.id_properties_clear` - `bpy_struct.id_properties_ensure` - `bpy_struct.id_properties_ui` - `bpy_struct.is_property_hidden` - `bpy_struct.is_property_overridable_library` - `bpy_struct.is_property_readonly` - `bpy_struct.is_property_set` - `bpy_struct.items` | - `bpy_struct.keyframe_delete` - `bpy_struct.keyframe_insert` - `bpy_struct.keys` - `bpy_struct.path_from_id` - `bpy_struct.path_from_module` - `bpy_struct.path_resolve` - `bpy_struct.pop` - `bpy_struct.property_overridable_library_set` - `bpy_struct.property_unset` - `bpy_struct.rna_ancestors` - `bpy_struct.type_recast` - `bpy_struct.values` |
| --- | --- |

## References

| - `bpy.context.active_node` - `bpy.context.selected_nodes` - `bpy.context.texture_node` - `GeometryNodeForeachGeometryElementInput.paired_output` - `GeometryNodeMenuSwitch.enum_definition` - `GeometryNodeRepeatInput.paired_output` - `GeometryNodeSimulationInput.paired_output` - `Node.copy` - `Node.parent` - `NodeClosureInput.paired_output` - `NodeLink.from_node` - `NodeLink.to_node` - `NodeSocket.draw` - `NodeSocket.draw_color` - `NodeSocket.node` - `NodeSocketStandard.draw` - `NodeSocketStandard.draw_color` - `NodeTree.nodes` - `NodeTreeInterfaceSocket.from_socket` - `NodeTreeInterfaceSocket.init_socket` - `NodeTreeInterfaceSocketBool.from_socket` - `NodeTreeInterfaceSocketBool.init_socket` - `NodeTreeInterfaceSocketBundle.from_socket` - `NodeTreeInterfaceSocketBundle.init_socket` - `NodeTreeInterfaceSocketClosure.from_socket` - `NodeTreeInterfaceSocketClosure.init_socket` - `NodeTreeInterfaceSocketCollection.from_socket` - `NodeTreeInterfaceSocketCollection.init_socket` - `NodeTreeInterfaceSocketColor.from_socket` - `NodeTreeInterfaceSocketColor.init_socket` - `NodeTreeInterfaceSocketFloat.from_socket` - `NodeTreeInterfaceSocketFloat.init_socket` - `NodeTreeInterfaceSocketFloatAngle.from_socket` - `NodeTreeInterfaceSocketFloatAngle.init_socket` - `NodeTreeInterfaceSocketFloatColorTemperature.from_socket` - `NodeTreeInterfaceSocketFloatColorTemperature.init_socket` - `NodeTreeInterfaceSocketFloatDistance.from_socket` - `NodeTreeInterfaceSocketFloatDistance.init_socket` - `NodeTreeInterfaceSocketFloatFactor.from_socket` - `NodeTreeInterfaceSocketFloatFactor.init_socket` - `NodeTreeInterfaceSocketFloatFrequency.from_socket` - `NodeTreeInterfaceSocketFloatFrequency.init_socket` - `NodeTreeInterfaceSocketFloatMass.from_socket` - `NodeTreeInterfaceSocketFloatMass.init_socket` - `NodeTreeInterfaceSocketFloatPercentage.from_socket` - `NodeTreeInterfaceSocketFloatPercentage.init_socket` - `NodeTreeInterfaceSocketFloatPixel.from_socket` - `NodeTreeInterfaceSocketFloatPixel.init_socket` - `NodeTreeInterfaceSocketFloatTime.from_socket` - `NodeTreeInterfaceSocketFloatTime.init_socket` - `NodeTreeInterfaceSocketFloatTimeAbsolute.from_socket` - `NodeTreeInterfaceSocketFloatTimeAbsolute.init_socket` - `NodeTreeInterfaceSocketFloatUnsigned.from_socket` - `NodeTreeInterfaceSocketFloatUnsigned.init_socket` - `NodeTreeInterfaceSocketFloatWavelength.from_socket` - `NodeTreeInterfaceSocketFloatWavelength.init_socket` - `NodeTreeInterfaceSocketGeometry.from_socket` - `NodeTreeInterfaceSocketGeometry.init_socket` - `NodeTreeInterfaceSocketImage.from_socket` - `NodeTreeInterfaceSocketImage.init_socket` - `NodeTreeInterfaceSocketInt.from_socket` - `NodeTreeInterfaceSocketInt.init_socket` - `NodeTreeInterfaceSocketIntFactor.from_socket` - `NodeTreeInterfaceSocketIntFactor.init_socket` - `NodeTreeInterfaceSocketIntPercentage.from_socket` - `NodeTreeInterfaceSocketIntPercentage.init_socket` - `NodeTreeInterfaceSocketIntPixel.from_socket` - `NodeTreeInterfaceSocketIntPixel.init_socket` - `NodeTreeInterfaceSocketIntUnsigned.from_socket` - `NodeTreeInterfaceSocketIntUnsigned.init_socket` - `NodeTreeInterfaceSocketIntVector2D.from_socket` - `NodeTreeInterfaceSocketIntVector2D.init_socket` - `NodeTreeInterfaceSocketIntVector3D.from_socket` - `NodeTreeInterfaceSocketIntVector3D.init_socket` - `NodeTreeInterfaceSocketIntVectorFactor2D.from_socket` - `NodeTreeInterfaceSocketIntVectorFactor2D.init_socket` - `NodeTreeInterfaceSocketIntVectorFactor3D.from_socket` - `NodeTreeInterfaceSocketIntVectorFactor3D.init_socket` - `NodeTreeInterfaceSocketIntVectorPercentage2D.from_socket` - `NodeTreeInterfaceSocketIntVectorPercentage2D.init_socket` - `NodeTreeInterfaceSocketIntVectorPercentage3D.from_socket` - `NodeTreeInterfaceSocketIntVectorPercentage3D.init_socket` - `NodeTreeInterfaceSocketIntVectorPixel2D.from_socket` - `NodeTreeInterfaceSocketIntVectorPixel2D.init_socket` - `NodeTreeInterfaceSocketIntVectorPixel3D.from_socket` - `NodeTreeInterfaceSocketIntVectorPixel3D.init_socket` - `NodeTreeInterfaceSocketIntVectorUnsigned2D.from_socket` - `NodeTreeInterfaceSocketIntVectorUnsigned2D.init_socket` - `NodeTreeInterfaceSocketIntVectorUnsigned3D.from_socket` | - `NodeTreeInterfaceSocketIntVectorUnsigned3D.init_socket` - `NodeTreeInterfaceSocketMaterial.from_socket` - `NodeTreeInterfaceSocketMaterial.init_socket` - `NodeTreeInterfaceSocketMatrix.from_socket` - `NodeTreeInterfaceSocketMatrix.init_socket` - `NodeTreeInterfaceSocketMenu.from_socket` - `NodeTreeInterfaceSocketMenu.init_socket` - `NodeTreeInterfaceSocketObject.from_socket` - `NodeTreeInterfaceSocketObject.init_socket` - `NodeTreeInterfaceSocketRotation.from_socket` - `NodeTreeInterfaceSocketRotation.init_socket` - `NodeTreeInterfaceSocketShader.from_socket` - `NodeTreeInterfaceSocketShader.init_socket` - `NodeTreeInterfaceSocketString.from_socket` - `NodeTreeInterfaceSocketString.init_socket` - `NodeTreeInterfaceSocketStringFilePath.from_socket` - `NodeTreeInterfaceSocketStringFilePath.init_socket` - `NodeTreeInterfaceSocketTexture.from_socket` - `NodeTreeInterfaceSocketTexture.init_socket` - `NodeTreeInterfaceSocketVector.from_socket` - `NodeTreeInterfaceSocketVector.init_socket` - `NodeTreeInterfaceSocketVector2D.from_socket` - `NodeTreeInterfaceSocketVector2D.init_socket` - `NodeTreeInterfaceSocketVector4D.from_socket` - `NodeTreeInterfaceSocketVector4D.init_socket` - `NodeTreeInterfaceSocketVectorAcceleration.from_socket` - `NodeTreeInterfaceSocketVectorAcceleration.init_socket` - `NodeTreeInterfaceSocketVectorAcceleration2D.from_socket` - `NodeTreeInterfaceSocketVectorAcceleration2D.init_socket` - `NodeTreeInterfaceSocketVectorAcceleration4D.from_socket` - `NodeTreeInterfaceSocketVectorAcceleration4D.init_socket` - `NodeTreeInterfaceSocketVectorDirection.from_socket` - `NodeTreeInterfaceSocketVectorDirection.init_socket` - `NodeTreeInterfaceSocketVectorDirection2D.from_socket` - `NodeTreeInterfaceSocketVectorDirection2D.init_socket` - `NodeTreeInterfaceSocketVectorDirection4D.from_socket` - `NodeTreeInterfaceSocketVectorDirection4D.init_socket` - `NodeTreeInterfaceSocketVectorEuler.from_socket` - `NodeTreeInterfaceSocketVectorEuler.init_socket` - `NodeTreeInterfaceSocketVectorEuler2D.from_socket` - `NodeTreeInterfaceSocketVectorEuler2D.init_socket` - `NodeTreeInterfaceSocketVectorEuler4D.from_socket` - `NodeTreeInterfaceSocketVectorEuler4D.init_socket` - `NodeTreeInterfaceSocketVectorFactor.from_socket` - `NodeTreeInterfaceSocketVectorFactor.init_socket` - `NodeTreeInterfaceSocketVectorFactor2D.from_socket` - `NodeTreeInterfaceSocketVectorFactor2D.init_socket` - `NodeTreeInterfaceSocketVectorFactor4D.from_socket` - `NodeTreeInterfaceSocketVectorFactor4D.init_socket` - `NodeTreeInterfaceSocketVectorPercentage.from_socket` - `NodeTreeInterfaceSocketVectorPercentage.init_socket` - `NodeTreeInterfaceSocketVectorPercentage2D.from_socket` - `NodeTreeInterfaceSocketVectorPercentage2D.init_socket` - `NodeTreeInterfaceSocketVectorPercentage4D.from_socket` - `NodeTreeInterfaceSocketVectorPercentage4D.init_socket` - `NodeTreeInterfaceSocketVectorPixel.from_socket` - `NodeTreeInterfaceSocketVectorPixel.init_socket` - `NodeTreeInterfaceSocketVectorPixel2D.from_socket` - `NodeTreeInterfaceSocketVectorPixel2D.init_socket` - `NodeTreeInterfaceSocketVectorPixel4D.from_socket` - `NodeTreeInterfaceSocketVectorPixel4D.init_socket` - `NodeTreeInterfaceSocketVectorTranslation.from_socket` - `NodeTreeInterfaceSocketVectorTranslation.init_socket` - `NodeTreeInterfaceSocketVectorTranslation2D.from_socket` - `NodeTreeInterfaceSocketVectorTranslation2D.init_socket` - `NodeTreeInterfaceSocketVectorTranslation4D.from_socket` - `NodeTreeInterfaceSocketVectorTranslation4D.init_socket` - `NodeTreeInterfaceSocketVectorVelocity.from_socket` - `NodeTreeInterfaceSocketVectorVelocity.init_socket` - `NodeTreeInterfaceSocketVectorVelocity2D.from_socket` - `NodeTreeInterfaceSocketVectorVelocity2D.init_socket` - `NodeTreeInterfaceSocketVectorVelocity4D.from_socket` - `NodeTreeInterfaceSocketVectorVelocity4D.init_socket` - `NodeTreeInterfaceSocketVectorXYZ.from_socket` - `NodeTreeInterfaceSocketVectorXYZ.init_socket` - `NodeTreeInterfaceSocketVectorXYZ2D.from_socket` - `NodeTreeInterfaceSocketVectorXYZ2D.init_socket` - `NodeTreeInterfaceSocketVectorXYZ4D.from_socket` - `NodeTreeInterfaceSocketVectorXYZ4D.init_socket` - `Nodes.active` - `Nodes.new` - `Nodes.remove` - `NodesModifierBake.node` - `RenderEngine.update_script_node` - `SpaceNodeEditorPath.append` - `UILayout.template_node_inputs` - `UILayout.template_node_link` - `UILayout.template_node_view` |
| --- | --- |
