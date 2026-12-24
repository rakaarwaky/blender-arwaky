"""Repo-root pytest bootstrap.

Install a ``bpy`` stub into ``sys.modules`` early enough that the
``blender_mcp_addon`` package (which imports ``bpy`` at module level) can be
imported by its handler-level regression tests without a Blender install.
"""

from __future__ import annotations

import sys
import types
from types import SimpleNamespace

if "bpy" not in sys.modules:
    _bpy_stub = types.ModuleType("bpy")
    _bpy_stub.data = SimpleNamespace()  # type: ignore[attr-defined]
    _bpy_stub.context = SimpleNamespace()  # type: ignore[attr-defined]
    _bpy_stub.ops = SimpleNamespace()  # type: ignore[attr-defined]
    _bpy_stub.app = SimpleNamespace(background=True)  # type: ignore[attr-defined]
    _bpy_stub.types = SimpleNamespace()  # type: ignore[attr-defined]
    sys.modules["bpy"] = _bpy_stub

if "mathutils" not in sys.modules:
    _mathutils_stub = types.ModuleType("mathutils")
    _Vector = lambda *components: tuple(float(c) for c in components)  # noqa: E731
    _Quaternion = lambda *components: tuple(float(c) for c in components)  # noqa: E731
    _Matrix = lambda *components: tuple(float(c) for c in components)  # noqa: E731
    _Euler = lambda *components: tuple(float(c) for c in components)  # noqa: E731
    _mathutils_stub.Vector = _Vector  # type: ignore[attr-defined]
    _mathutils_stub.Quaternion = _Quaternion  # type: ignore[attr-defined]
    _mathutils_stub.Matrix = _Matrix  # type: ignore[attr-defined]
    _mathutils_stub.Euler = _Euler  # type: ignore[attr-defined]
    sys.modules["mathutils"] = _mathutils_stub  # type: ignore[module-import]
