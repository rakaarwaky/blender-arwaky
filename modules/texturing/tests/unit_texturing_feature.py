"""Unit and integration tests for modules/texturing (FR-Texturing-001..006)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from modules.cli.src.surface_cli_action_router import CliActionRouter
from modules.mcp.src.root_mcp_container import McpContainer
from modules.security.src.contract_security_protocol import IValidatePathProtocol
from modules.security.src.root_security_container import create_security_feature
from modules.security.src.taxonomy_security_vo import PathValidationVO
from modules.shared.src.taxonomy_core_vo import ToolName
from modules.texturing.src import (
    TEXTURING_ACTIONS,
    ImageManagementRequestVO,
    ProceduralTextureRequestVO,
    TexturePaintRequestVO,
    TexturingContainer,
    UdimTileRequestVO,
    VertexPaintRequestVO,
    WeightPaintRequestVO,
    create_texturing_feature,
)


class FakeGateway:
    """In-memory gateway recording Blender Python payloads."""

    def __init__(self, payload: dict[str, object] | None = None) -> None:
        self.calls: list[str] = []
        self._payload = payload or {}

    async def execute_blender_code(self, code: str) -> dict[str, object]:
        self.calls.append(code)
        return dict(self._payload)


class FakePathValidator(IValidatePathProtocol):
    """Test path validator recording requests and enforcing allow/deny."""

    def __init__(self, *, allowed: bool = True, reason: str = "denied by policy") -> None:
        self.allowed = allowed
        self.reason = reason
        self.requests: list[PathValidationVO] = []

    async def validate_path(self, request: PathValidationVO) -> PathValidationVO:
        self.requests.append(request)
        return PathValidationVO(
            target_path=request.target_path,
            access_mode=request.access_mode,
            allowed=self.allowed,
            denial_reason=None if self.allowed else self.reason,
        )


def test_fr_texturing_001_image_management_and_security_delegation(tmp_path: Path) -> None:
    gateway = FakeGateway({"changed": True, "name": "Albedo", "width": 1024, "height": 1024, "channels": 4})
    validator = FakePathValidator(allowed=True)
    texturing = create_texturing_feature(gateway, security_validator=validator)

    created = asyncio.run(
        texturing.create_image(ImageManagementRequestVO(name="Albedo", width=1024, height=1024, color_space="sRGB"))
    )
    assert created.name == "Albedo"  # nosec B101
    assert created.width == 1024  # nosec B101
    assert len(gateway.calls) == 1  # nosec B101

    img_path = str(tmp_path / "albedo.png")
    opened = asyncio.run(texturing.open_image(ImageManagementRequestVO(name="Albedo", filepath=img_path)))
    assert opened.changed is True  # nosec B101
    assert len(validator.requests) == 1  # nosec B101
    assert validator.requests[0].target_path == img_path  # nosec B101

    resized = asyncio.run(texturing.resize_image(ImageManagementRequestVO(name="Albedo", width=512, height=512)))
    assert resized.changed is True  # nosec B101

    reloaded = asyncio.run(texturing.reload_image(ImageManagementRequestVO(name="Albedo")))
    assert reloaded.changed is True  # nosec B101

    transformed = asyncio.run(
        texturing.transform_image(ImageManagementRequestVO(name="Albedo", operation="FLIP_HORIZONTAL"))
    )
    assert transformed.changed is True  # nosec B101


def test_fr_texturing_001_open_image_denies_traversal_before_gateway() -> None:
    gateway = FakeGateway()
    security = create_security_feature()
    texturing = create_texturing_feature(gateway, security_validator=security)

    with pytest.raises(ValueError, match="Path traversal"):
        asyncio.run(
            texturing.open_image(
                ImageManagementRequestVO(name="Secret", filepath="../../etc/passwd"),
            )
        )
    assert gateway.calls == []  # nosec B101


def test_fr_texturing_001_validation_bounds() -> None:
    texturing = create_texturing_feature(FakeGateway())

    with pytest.raises(ValueError, match="image name"):
        asyncio.run(texturing.create_image(ImageManagementRequestVO(name="   ")))
    with pytest.raises(ValueError, match="dimensions"):
        asyncio.run(texturing.create_image(ImageManagementRequestVO(name="Bad", width=0, height=1024)))
    with pytest.raises(ValueError, match="dimensions"):
        asyncio.run(texturing.create_image(ImageManagementRequestVO(name="Bad", width=16385, height=1024)))
    with pytest.raises(ValueError, match="color space"):
        asyncio.run(texturing.create_image(ImageManagementRequestVO(name="Bad", color_space="CMYK")))
    with pytest.raises(ValueError, match="filepath"):
        asyncio.run(texturing.open_image(ImageManagementRequestVO(name="NoPath", filepath="")))
    with pytest.raises(ValueError, match="transform"):
        asyncio.run(texturing.transform_image(ImageManagementRequestVO(name="Img", operation="ROTATE")))


def test_fr_texturing_002_texture_paint_and_bounds() -> None:
    gateway = FakeGateway({"changed": True, "target_name": "Cube", "reference": "BASE_COLOR"})
    texturing = create_texturing_feature(gateway)

    slot = asyncio.run(
        texturing.add_paint_slot(
            TexturePaintRequestVO(object_name="Cube", slot_type="BASE_COLOR", width=512, height=512)
        )
    )
    assert slot.changed is True  # nosec B101
    assert slot.target_name == "Cube"  # nosec B101

    painted = asyncio.run(
        texturing.apply_texture_paint(
            TexturePaintRequestVO(
                object_name="Cube",
                color=(0.5, 0.2, 0.1, 1.0),
                stroke_points=((0.0, 0.0, 0.0), (1.0, 0.0, 0.0)),
            )
        )
    )
    assert painted.changed is True  # nosec B101

    projected = asyncio.run(
        texturing.project_image_paint(
            TexturePaintRequestVO(object_name="Cube", slot_type="BASE_COLOR", image_name="Albedo")
        )
    )
    assert projected.reference == "BASE_COLOR"  # nosec B101

    with pytest.raises(ValueError, match="slot type"):
        asyncio.run(texturing.add_paint_slot(TexturePaintRequestVO(object_name="Cube", slot_type="INVALID")))
    with pytest.raises(ValueError, match="RGBA"):
        asyncio.run(
            texturing.apply_texture_paint(TexturePaintRequestVO(object_name="Cube", color=(1.5, 0.0, 0.0, 1.0)))
        )
    with pytest.raises(ValueError, match="stroke_points"):
        asyncio.run(
            texturing.apply_texture_paint(
                TexturePaintRequestVO(object_name="Cube", stroke_points=tuple((0.0, 0.0, 0.0) for _ in range(1001)))
            )
        )


def test_fr_texturing_003_vertex_paint_and_bounds() -> None:
    gateway = FakeGateway({"changed": True, "target_name": "Cube", "reference": "Col"})
    texturing = create_texturing_feature(gateway)

    res_set = asyncio.run(texturing.set_vertex_color(VertexPaintRequestVO(object_name="Cube", layer_name="Col")))
    res_smooth = asyncio.run(texturing.smooth_vertex_color(VertexPaintRequestVO(object_name="Cube", layer_name="Col")))
    res_dirt = asyncio.run(
        texturing.bake_vertex_dirt(
            VertexPaintRequestVO(object_name="Cube", layer_name="Col", blur_strength=0.5, dirt_angle=90.0)
        )
    )
    res_adj = asyncio.run(
        texturing.adjust_vertex_color(
            VertexPaintRequestVO(object_name="Cube", layer_name="Col", operation="HSV", hue=0.5)
        )
    )
    assert all(r.changed for r in (res_set, res_smooth, res_dirt, res_adj))  # nosec B101

    with pytest.raises(ValueError, match="blur_strength"):
        asyncio.run(texturing.bake_vertex_dirt(VertexPaintRequestVO(object_name="Cube", blur_strength=1.5)))
    with pytest.raises(ValueError, match="dirt_angle"):
        asyncio.run(texturing.bake_vertex_dirt(VertexPaintRequestVO(object_name="Cube", dirt_angle=200.0)))
    with pytest.raises(ValueError, match="adjustment"):
        asyncio.run(texturing.adjust_vertex_color(VertexPaintRequestVO(object_name="Cube", operation="INVERT")))


def test_fr_texturing_004_weight_paint_and_bounds() -> None:
    gateway = FakeGateway({"changed": True, "target_name": "Cube", "reference": "Spine"})
    texturing = create_texturing_feature(gateway)

    res_set = asyncio.run(
        texturing.set_weight(WeightPaintRequestVO(object_name="Cube", vertex_group="Spine", weight=0.75))
    )
    res_grad = asyncio.run(
        texturing.apply_weight_gradient(
            WeightPaintRequestVO(
                object_name="Cube",
                vertex_group="Spine",
                weight=1.0,
                gradient_points=((0.0, 0.0), (100.0, 100.0)),
            )
        )
    )
    res_bones = asyncio.run(
        texturing.assign_weights_from_bones(
            WeightPaintRequestVO(object_name="Cube", vertex_group="Spine", mode="AUTOMATIC")
        )
    )
    assert all(r.changed for r in (res_set, res_grad, res_bones))  # nosec B101

    with pytest.raises(ValueError, match="weight"):
        asyncio.run(texturing.set_weight(WeightPaintRequestVO(object_name="Cube", vertex_group="Spine", weight=1.2)))
    with pytest.raises(ValueError, match="mode"):
        asyncio.run(
            texturing.assign_weights_from_bones(
                WeightPaintRequestVO(object_name="Cube", vertex_group="Spine", mode="MANUAL")
            )
        )


def test_fr_texturing_005_procedural_texture_and_bounds() -> None:
    gateway = FakeGateway({"changed": True, "target_name": "NoiseTex", "reference": "NOISE"})
    texturing = create_texturing_feature(gateway)

    res_tex = asyncio.run(
        texturing.create_texture(
            ProceduralTextureRequestVO(texture_name="NoiseTex", texture_type="NOISE", parameters={"noise_scale": 0.5})
        )
    )
    res_nodes = asyncio.run(
        texturing.configure_texture_nodes(
            ProceduralTextureRequestVO(
                texture_name="NoiseTex",
                node_specs=({"node_type": "TextureNodeTexNoise", "name": "N1"},),
            )
        )
    )
    assert res_tex.changed is True  # nosec B101
    assert res_nodes.changed is True  # nosec B101

    with pytest.raises(ValueError, match="texture type"):
        asyncio.run(
            texturing.create_texture(ProceduralTextureRequestVO(texture_name="Bad", texture_type="SHADER_MAGIC"))
        )
    with pytest.raises(ValueError, match="node count"):
        asyncio.run(
            texturing.configure_texture_nodes(
                ProceduralTextureRequestVO(
                    texture_name="NoiseTex",
                    node_specs=tuple({"node_type": "TextureNodeTexNoise"} for _ in range(257)),
                )
            )
        )


def test_fr_texturing_006_udim_and_render_slots() -> None:
    gateway = FakeGateway({"changed": True, "target_name": "UdimImg", "reference": "1001"})
    texturing = create_texturing_feature(gateway)

    added = asyncio.run(texturing.add_udim_tile(UdimTileRequestVO(image_name="UdimImg", tile_number=1001)))
    removed = asyncio.run(texturing.remove_udim_tile(UdimTileRequestVO(image_name="UdimImg", tile_number=1001)))
    slot = asyncio.run(
        texturing.manage_render_slot(UdimTileRequestVO(image_name="UdimImg", slot_index=1, operation="SET"))
    )
    assert all(r.changed for r in (added, removed, slot))  # nosec B101

    with pytest.raises(ValueError, match="tile_number"):
        asyncio.run(texturing.add_udim_tile(UdimTileRequestVO(image_name="UdimImg", tile_number=1000)))
    with pytest.raises(ValueError, match="tile_number"):
        asyncio.run(texturing.add_udim_tile(UdimTileRequestVO(image_name="UdimImg", tile_number=2001)))
    with pytest.raises(ValueError, match="slot_index"):
        asyncio.run(texturing.manage_render_slot(UdimTileRequestVO(image_name="UdimImg", slot_index=33)))
    with pytest.raises(ValueError, match="render slot"):
        asyncio.run(texturing.manage_render_slot(UdimTileRequestVO(image_name="UdimImg", operation="DELETE")))


def test_texturing_orchestrator_execute_and_container_wiring() -> None:
    gateway = FakeGateway({"changed": True, "name": "Tex", "target_name": "Cube", "width": 256, "height": 256})
    container = TexturingContainer(gateway)
    orch = container.orchestrator

    assert len(TEXTURING_ACTIONS) == 20  # nosec B101
    assert asyncio.run(orch.execute("create_image", {"name": "Tex", "width": 256, "height": 256}))["name"] == "Tex"  # nosec B101
    assert asyncio.run(orch.execute("add_paint_slot", {"object_name": "Cube"}))["changed"] is True  # nosec B101
    assert asyncio.run(orch.execute("set_vertex_color", {"object_name": "Cube"}))["changed"] is True  # nosec B101
    assert asyncio.run(orch.execute("set_weight", {"object_name": "Cube", "vertex_group": "G"}))["changed"] is True  # nosec B101
    assert asyncio.run(orch.execute("create_texture", {"texture_name": "T"}))["changed"] is True  # nosec B101
    assert asyncio.run(orch.execute("add_udim_tile", {"image_name": "Tex"}))["changed"] is True  # nosec B101

    with pytest.raises(ValueError, match="Unsupported texturing action"):
        asyncio.run(orch.execute("unknown_action", {}))


def test_cli_action_router_and_mcp_container_wiring() -> None:
    gateway = FakeGateway({"changed": True, "name": "CliImg", "width": 128, "height": 128})
    texturing = create_texturing_feature(gateway)
    router = CliActionRouter(launcher=object(), texturing=texturing)
    res = router.execute_action("create_image", {"name": "CliImg", "width": 128, "height": 128})
    assert res["name"] == "CliImg"  # nosec B101

    unwired_router = CliActionRouter(launcher=object())
    with pytest.raises(RuntimeError, match="Texturing aggregate is not configured"):
        unwired_router.execute_action("create_image", {"name": "CliImg"})

    mcp = McpContainer()
    mcp.wire()
    assert mcp.texturing is not None  # nosec B101
    with pytest.raises(ValueError, match="Path traversal"):
        asyncio.run(
            mcp.routing.route_tool_call(
                ToolName("execute_command"),
                {"action": "open_image", "args": {"name": "Bad", "filepath": "../../etc/passwd"}},
            )
        )
