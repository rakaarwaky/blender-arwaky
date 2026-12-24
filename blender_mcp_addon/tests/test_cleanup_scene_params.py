"""Tests that the addon ``BlenderMCPServer`` command handlers accept the
canonical post-PR-17 parameter shapes.

Regression coverage for the round-2 findings NEW-1/NEW-4:
``cleanup_scene`` must accept the ``scope``/``dry_run``/``protected_names``/
``force`` param shape declared in
``LAYOUT_ACTION_SCHEMAS["cleanup_scene"]`` (what the e2e smoke client sends),
with the legacy ``mode`` alias retained, and ``place_asset`` must accept
``asset_ref``.

``bpy`` is stubbed into ``sys.modules`` by the repo-root ``conftest.py``
before the addon package is imported.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
import bpy

from blender_mcp_addon.server import BlenderMCPServer


@pytest.fixture()
def orphans_purge() -> MagicMock:
    return MagicMock()


@pytest.fixture(autouse=True)
def _stub_bpy_data(orphans_purge: MagicMock):
    """Give the addon a mutable fake ``bpy.data`` for each test."""
    objects: list[SimpleNamespace] = []
    collections: list[SimpleNamespace] = []

    class _FakeObjects:
        def __contains__(self, obj) -> bool:
            return obj in objects

        def __iter__(self):
            return iter(objects)

        def __len__(self):
            return len(objects)

        def __getitem__(self, idx):
            return objects[idx]

        def get(self, name):
            return next((o for o in objects if o.name == name), None)

        def remove(self, obj, do_unlink=False):
            objects.remove(obj)

    class _FakeCollections:
        def __iter__(self):
            return iter(collections)

        def __getitem__(self, idx):
            return collections[idx]

        def get(self, name):
            return next((c for c in collections if c.name == name), None)

        def remove(self, col):
            collections.remove(col)

        def new(self, name):
            return SimpleNamespace(name=name, objects=[], children=[])

        def link(self, item):
            pass

    class _FakeMeshes:
        def __iter__(self):
            return iter([])

    bpy.data.objects = _FakeObjects()  # type: ignore[attr-defined]
    bpy.data.collections = _FakeCollections()  # type: ignore[attr-defined]
    bpy.data.meshes = _FakeMeshes()  # type: ignore[attr-defined]
    bpy.data.orphans_purge = orphans_purge  # type: ignore[attr-defined]


def test_cleanup_scene_accepts_new_scope_dry_run_shape():
    """NEW-1/NEW-4: the e2e smoke client's exact payload must not raise TypeError."""
    server = BlenderMCPServer()
    result = server.cleanup_scene(scope="ORPHANS", dry_run=True)
    assert result["scope"] == "ORPHANS"
    assert result["dry_run"] is True
    assert result["removed_count"] == 0


def test_cleanup_scene_scope_default_is_orphans():
    server = BlenderMCPServer()
    result = server.cleanup_scene()
    assert result["scope"] == "ORPHANS"


def test_cleanup_scene_rejects_unknown_scope():
    server = BlenderMCPServer()
    with pytest.raises(ValueError, match="Unsupported cleanup scope"):
        server.cleanup_scene(scope="INVALID_SCOPE")


def test_cleanup_scene_legacy_mode_alias_maps_to_scope():
    server = BlenderMCPServer()
    result = server.cleanup_scene(mode="meshes")
    assert result["scope"] == "ORPHANS"


def test_cleanup_scene_conflicting_scope_and_mode_rejected():
    server = BlenderMCPServer()
    with pytest.raises(ValueError, match="conflicting"):
        server.cleanup_scene(scope="ORPHANS", mode="all")


def test_cleanup_scene_orphans_non_dry_run_purges(orphans_purge):
    server = BlenderMCPServer()
    result = server.cleanup_scene(scope="ORPHANS", dry_run=False)
    assert result["dry_run"] is False
    orphans_purge.assert_called_once()


def test_cleanup_scene_all_unprotected_requires_force():
    server = BlenderMCPServer()
    with pytest.raises(ValueError, match="requires force=True"):
        server.cleanup_scene(scope="ALL_UNPROTECTED", dry_run=False, force=False)


def test_place_asset_accepts_asset_ref():
    """NEW-3: place_asset must accept the canonical ``asset_ref`` param name."""
    server = BlenderMCPServer()
    obj = SimpleNamespace(
        name="E2ECube",
        type="MESH",
        location=(1.0, 2.0, 3.0),
        rotation_euler=(0.0, 0.0, 0.0),
        scale=(1.0, 1.0, 1.0),
    )
    bpy.data.objects.get = lambda name: obj  # type: ignore[union-attr,method-assign]
    result = server.place_asset(asset_ref="E2ECube")
    assert result["asset_ref"] == "E2ECube"
    assert result["object_name"] == "E2ECube"
