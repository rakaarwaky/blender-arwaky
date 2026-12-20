# freestyle.utils

# Freestyle Utilities (freestyle.utils)

This module contains helper functions used for Freestyle style module writing.

Submodules

- [freestyle.utils submodule (freestyle.utils.ContextFunctions)](freestyle.utils.ContextFunctions.html)

`freestyle.utils.getCurrentScene()`

Returns the current scene.

**Returns:**

The current scene.

**Return type:**

[`bpy.types.Scene`](bpy.types.Scene.html#bpy.types.Scene)

`freestyle.utils.integrate(func, it, it_end, integration_type)`

Returns a single value from a set of values evaluated at each 0D element of this 1D element.

**Parameters:**
- **func** (`UnaryFunction0D`) – The UnaryFunction0D used to compute a value at each Interface0D.
- **it** (`Interface0DIterator`) – The Interface0DIterator used to iterate over the 0D elements of this 1D element. The integration will occur over the 0D elements starting from the one pointed by it.
- **it_end** (`Interface0DIterator`) – The Interface0DIterator pointing the end of the 0D elements of the 1D element.
- **integration_type** (`IntegrationType`) – The integration method used to compute a single value from a set of values.

**Returns:**

The single value obtained for the 1D element. The return value type is float if func is of the `UnaryFunction0DDouble` or `UnaryFunction0DFloat` type, and int if func is of the `UnaryFunction0DUnsigned` type.

**Return type:**

int | float

`freestyle.utils.angle_x_normal(it: Interface0DIterator)`

unsigned angle between a Point’s normal and the X axis, in radians

**Parameters:**

**it** (`Interface0DIterator`) – An iterator over Interface0D objects.

**Return type:**

float

`freestyle.utils.bound(lower, x, higher)`

Returns x bounded by a maximum and minimum value. Equivalent to: return min(max(x, lower), higher)

**Parameters:**
- **lower** (*float*) – Lower bound.
- **x** (*float*) – Value to clamp.
- **higher** (*float*) – Upper bound.

**Return type:**

float

`freestyle.utils.bounding_box(stroke)`

Returns the maximum and minimum coordinates (the bounding box) of the stroke’s vertices

**Parameters:**

**stroke** (`Stroke`) – A stroke.

**Return type:**

tuple[[`mathutils.Vector`](mathutils.html#mathutils.Vector), [`mathutils.Vector`](mathutils.html#mathutils.Vector)]

`freestyle.utils.curvature_from_stroke_vertex(svert)`

The 3D curvature of an stroke vertex’ underlying geometry

The result is None or in the range [-inf, inf]

**Parameters:**

**svert** (`StrokeVertex`) – A stroke vertex.

**Return type:**

float | None

`freestyle.utils.find_matching_vertex(id, it)`

Finds the matching vertex, or returns None.

**Parameters:**
- **id** (`Id`) – The ID to match.
- **it** (`AdjacencyIterator`) – An iterator over candidate ViewEdges.

**Return type:**

`ViewEdge` | None

`freestyle.utils.get_chain_length(ve, orientation)`

Returns the 2d length of a given ViewEdge.

**Parameters:**
- **ve** (`ViewEdge`) – The ViewEdge whose chain length to compute.
- **orientation** (*bool*) – Direction in which to traverse the chain.

**Return type:**

float

`freestyle.utils.get_object_name(stroke)`

Returns the name of the object that this stroke is drawn on.

**Parameters:**

**stroke** (`Stroke`) – A stroke.

**Return type:**

str | None

`freestyle.utils.get_strokes()`

Get all strokes that are currently available

`freestyle.utils.get_test_stroke()`

Returns a static stroke object for testing

`freestyle.utils.is_poly_clockwise(stroke)`

True if the stroke is orientated in a clockwise way, False otherwise

**Parameters:**

**stroke** (`Stroke`) – A stroke whose orientation is tested.

**Return type:**

bool

`freestyle.utils.iter_distance_along_stroke(stroke)`

Yields the absolute distance along the stroke up to the current vertex.

**Parameters:**

**stroke** (`Stroke`) – A stroke.

`freestyle.utils.iter_distance_from_camera(stroke, range_min, range_max, normfac)`

Yields the distance to the camera relative to the maximum possible distance for every stroke vertex, constrained by given minimum and maximum values.

**Parameters:**
- **stroke** (`Stroke`) – A stroke.
- **range_min** (*float*) – Distances below this value are clamped to 0.
- **range_max** (*float*) – Distances above this value are clamped to 1.
- **normfac** (*float*) – Normalization factor applied to `distance - range_min`.

`freestyle.utils.iter_distance_from_object(stroke, location, range_min, range_max, normfac)`

yields the distance to the given object relative to the maximum possible distance for every stroke vertex, constrained by given minimum and maximum values.

**Parameters:**
- **stroke** (`Stroke`) – A stroke.
- **location** ([`mathutils.Vector`](mathutils.html#mathutils.Vector)) – Reference location in 3D space.
- **range_min** (*float*) – Distances below this value are clamped to 0.
- **range_max** (*float*) – Distances above this value are clamped to 1.
- **normfac** (*float*) – Normalization factor applied to `distance - range_min`.

`freestyle.utils.iter_material_value(stroke, func, attribute)`

Yields a specific material attribute from the vertex’ underlying material.

**Parameters:**
- **stroke** (`Stroke`) – A stroke.
- **func** (Callable[[`Interface0DIterator`], [`freestyle.types.Material`](freestyle.types.html#freestyle.types.Material)]) – A function returning a material for the iterator’s current vertex.
- **attribute** (*str*) – The material attribute name (e.g. `LINE`, `DIFF`, `ALPHA`).

`freestyle.utils.iter_t2d_along_stroke(stroke)`

Yields the progress along the stroke.

**Parameters:**

**stroke** (`Stroke`) – A stroke.

`freestyle.utils.material_from_fedge(fe)`

Get the diffuse RGBA color from an FEdge.

**Parameters:**

**fe** (`FEdge`) – An FEdge.

**Return type:**

[`freestyle.types.Material`](freestyle.types.html#freestyle.types.Material) | None

`freestyle.utils.normal_at_I0D(it: Interface0DIterator) → Vector`

Normal at an Interface0D object. In contrast to Normal2DF0D this

function uses the actual data instead of underlying Fedge objects.

**Parameters:**

**it** (`Interface0DIterator`) – An iterator over Interface0D objects.

**Return type:**

[`mathutils.Vector`](mathutils.html#mathutils.Vector)

`freestyle.utils.pairwise(iterable, types=None)`

Yields a tuple containing the previous and current object.

**Parameters:**
- **iterable** (*Iterable**[**Any**]*) – An iterable of items.
- **types** (*tuple**[**type**, **...**] **| **None*) – Container types for which the iterator’s `incremented()` method is used instead of standard tee-based pairing. When `None` defaults to `(Stroke, StrokeVertexIterator)`.

`freestyle.utils.rgb_to_bw(r, g, b)`

Method to convert rgb to a bw intensity value.

**Parameters:**
- **r** (*float*) – Red channel (0..1).
- **g** (*float*) – Green channel (0..1).
- **b** (*float*) – Blue channel (0..1).

**Return type:**

float

`freestyle.utils.simplify(points, tolerance)`

Simplifies a set of points.

**Parameters:**
- **points** (Sequence[[`mathutils.Vector`](mathutils.html#mathutils.Vector)]) – Points to simplify.
- **tolerance** (*float*) – Maximum allowed deviation from the original curve.

**Return type:**

tuple

`freestyle.utils.stroke_curvature(it)`

Compute the 2D curvature at the stroke vertex pointed by the iterator ‘it’. K = 1 / R where R is the radius of the circle going through the current vertex and its neighbors

**Parameters:**

**it** (`StrokeVertexIterator`) – An iterator over a stroke’s vertices.

`freestyle.utils.stroke_normal(stroke)`

Compute the 2D normal at the stroke vertex pointed by the iterator ‘it’. It is noted that Normal2DF0D computes normals based on underlying FEdges instead, which is inappropriate for strokes when they have already been modified by stroke geometry modifiers.

The returned normals are dynamic: they update when the vertex position (and therefore the vertex normal) changes. for use in geometry modifiers it is advised to cast this generator function to a tuple or list

**Parameters:**

**stroke** (`Stroke`) – A stroke.

`freestyle.utils.tripplewise(iterable)`

Yields a tuple containing the current object and its immediate neighbors.

**Parameters:**

**iterable** (*Iterable**[**Any**]*) – An iterable of items.

`class freestyle.utils.BoundingBox`

Object representing a bounding box consisting out of 2 2D vectors

`inside(other)`

True if self inside other, False otherwise.

**Parameters:**

**other** ([`BoundingBox`](#freestyle.utils.BoundingBox)) – Another bounding box to test containment against.

**Return type:**

bool

`classmethod from_sequence(sequence)`

BoundingBox from sequence of 2D or 3D Vector objects.

**Parameters:**

**sequence** (Iterable[[`mathutils.Vector`](mathutils.html#mathutils.Vector)]) – An iterable of vectors to compute the box from.

**Return type:**

[`BoundingBox`](#freestyle.utils.BoundingBox)

Special Methods

`__repr__()`

**Return type:**

str

`class freestyle.utils.StrokeCollector`

Collects and Stores stroke objects

`shade(stroke)`

**Parameters:**

**stroke** (`Stroke`) – The stroke to collect.
