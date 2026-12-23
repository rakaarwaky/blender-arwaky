"""Unit tests for FR-Render-005..009 executors and 9-subsystem RenderOrchestrator/RenderContainer."""

from __future__ import annotations

import json

import pytest

from modules.render.src.contract_render_aggregate import IRenderAggregate
from modules.render.src.root_render_container import create_render_container
from modules.render.src.taxonomy_render_vo import (
    BakeVO,
    CameraConfigVO,
    ColorManagementVO,
    FreestyleVO,
    RenderSettingsVO,
    ViewLayerVO,
)
from modules.shared.src.taxonomy_core_vo import (
    ImageFormat,
    ObjectName,
    Prompt,
    PythonCode,
    RenderEngine,
    ResolutionX,
    ResolutionY,
)


class _StubCodeExecutor:
    def __init__(self, response: dict[str, object] | None = None, *, raise_exc: bool = False) -> None:
        self.calls: list[str] = []
        self._response = response or {}
        self._raise_exc = raise_exc

    async def execute_python(self, code: PythonCode) -> Prompt:
        self.calls.append(str(code))
        if self._raise_exc:
            raise RuntimeError("boom")
        return Prompt(json.dumps(self._response))


class _StubSecurityValidator:
    async def validate_path(self) -> object:  # pragma: no cover - simple stub
        return type("Result", (), {"is_valid": True, "errors": []})()


@pytest.mark.asyncio
async def test_fr_rnd_005_render_settings_success_and_preset_normalization() -> None:
    executor = _StubCodeExecutor(
        {
            "applied_resolution_x": 1920,
            "applied_resolution_y": 1080,
            "applied_format": "PNG",
            "preset_normalized": True,
        }
    )
    container = create_render_container(code_executor=executor, security_validator=_StubSecurityValidator())
    orchestrator = container.get_orchestrator()
    assert isinstance(orchestrator, IRenderAggregate)  # nosec B101

    req = RenderSettingsVO(
        engine=RenderEngine("CYCLES"),
        resolution_x=ResolutionX(1920),
        resolution_y=ResolutionY(1080),
        file_format=ImageFormat("PNG"),
        cycles_preset="nonexistent_preset",
    )
    res = await orchestrator.configure_render_settings(req)
    assert res.success is True  # nosec B101
    assert res.preset_normalized is True  # nosec B101
    assert res.cycles_preset == "Default"  # nosec B101
    assert res.applied_resolution_x == 1920  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_005_render_settings_validation_errors() -> None:
    executor = _StubCodeExecutor()
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    bad_res = await orchestrator.configure_render_settings(
        RenderSettingsVO(resolution_x=ResolutionX(0), resolution_y=ResolutionY(1080))
    )
    assert bad_res.success is False  # nosec B101
    assert not executor.calls  # nosec B101

    bad_pct = await orchestrator.configure_render_settings(RenderSettingsVO(resolution_percentage=1))
    assert bad_pct.success is False  # nosec B101

    bad_codec_without_ffmpeg = await orchestrator.configure_render_settings(
        RenderSettingsVO(file_format=ImageFormat("PNG"), ffmpeg_video_codec="H264")
    )
    assert bad_codec_without_ffmpeg.success is False  # nosec B101

    bad_ffmpeg_missing_codec = await orchestrator.configure_render_settings(
        RenderSettingsVO(file_format=ImageFormat("FFMPEG"), ffmpeg_format="FFMPEG", ffmpeg_video_codec=None)
    )
    assert bad_ffmpeg_missing_codec.success is False  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_006_view_layer_success_and_validation() -> None:
    executor = _StubCodeExecutor({"resolved_layer_ref": "ViewLayer", "applied_passes": ["COMBINED", "Z"]})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    res = await orchestrator.configure_view_layer(
        ViewLayerVO(view_layer_name="ViewLayer", passes=("COMBINED", "Z"), exposure=0.5)
    )
    assert res.success is True  # nosec B101
    assert res.resolved_layer_ref == "ViewLayer"  # nosec B101
    assert res.applied_passes == ("COMBINED", "Z")  # nosec B101

    workbench_res = await orchestrator.configure_view_layer(
        ViewLayerVO(view_layer_name="ViewLayer", passes=("COMBINED",), render_engine="BLENDER_WORKBENCH")
    )
    assert workbench_res.success is False  # nosec B101

    empty_name = await orchestrator.configure_view_layer(ViewLayerVO(view_layer_name=""))
    assert empty_name.success is False  # nosec B101

    bad_exposure = await orchestrator.configure_view_layer(ViewLayerVO(exposure=25.0))
    assert bad_exposure.success is False  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_007_color_management_success_and_validation() -> None:
    executor = _StubCodeExecutor({"applied_view_transform": "AgX", "applied_look": "AgX - Medium High Contrast"})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    res = await orchestrator.configure_color_management(
        ColorManagementVO(view_transform="AgX", look="AgX - Medium High Contrast", display_device="sRGB")
    )
    assert res.success is True  # nosec B101
    assert res.applied_view_transform == "AgX"  # nosec B101

    bad_vt = await orchestrator.configure_color_management(ColorManagementVO(view_transform="InvalidTransform"))
    assert bad_vt.success is False  # nosec B101
    assert "AgX" in str(bad_vt.message)  # nosec B101

    bad_dd = await orchestrator.configure_color_management(ColorManagementVO(display_device="InvalidDisplay"))
    assert bad_dd.success is False  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_008_bake_success_and_validation() -> None:
    executor = _StubCodeExecutor({"baked_image_ref": "BakedCombined"})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    res = await orchestrator.bake_objects(
        BakeVO(target_objects=("Cube",), bake_type="COMBINED", image_name="BakedCombined")
    )
    assert res.success is True  # nosec B101
    assert res.baked_image_ref == "BakedCombined"  # nosec B101

    no_targets = await orchestrator.bake_objects(BakeVO(target_objects=(), image_name="BakedCombined"))
    assert no_targets.success is False  # nosec B101

    bad_type = await orchestrator.bake_objects(
        BakeVO(target_objects=("Cube",), bake_type="INVALID", image_name="BakedCombined")
    )
    assert bad_type.success is False  # nosec B101

    no_image = await orchestrator.bake_objects(BakeVO(target_objects=("Cube",), image_name=""))
    assert no_image.success is False  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_009_freestyle_success_and_validation() -> None:
    executor = _StubCodeExecutor({"applied_modules": ["LINES", "CREASE"]})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    res = await orchestrator.configure_freestyle(
        FreestyleVO(view_layer_name="ViewLayer", modules=("LINES", "CREASE"), line_width=1.5)
    )
    assert res.success is True  # nosec B101
    assert res.applied_modules == ("LINES", "CREASE")  # nosec B101

    bad_width = await orchestrator.configure_freestyle(FreestyleVO(line_width=20.0))
    assert bad_width.success is False  # nosec B101

    bad_color = await orchestrator.configure_freestyle(FreestyleVO(color=(1.5, 0.0, 0.0, 1.0)))
    assert bad_color.success is False  # nosec B101

    bad_mod = await orchestrator.configure_freestyle(FreestyleVO(modules=("UnknownModule",)))
    assert bad_mod.success is False  # nosec B101


@pytest.mark.asyncio
async def test_render_orchestrator_exposes_all_nine_subsystems() -> None:
    executor = _StubCodeExecutor({"camera_reference": "Camera", "final_focal_length": 50.0})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    cam_res = await orchestrator.configure_camera(CameraConfigVO(camera_ref=ObjectName("Camera")))
    assert cam_res.success is True  # nosec B101

    for method_name in (
        "capture_viewport",
        "render_scene",
        "configure_camera",
        "configure_hdri",
        "configure_render_settings",
        "configure_view_layer",
        "configure_color_management",
        "bake_objects",
        "configure_freestyle",
    ):
        assert callable(getattr(orchestrator, method_name))  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_005_cycles_preset_warning_ffmpeg_and_quality_guards() -> None:
    executor = _StubCodeExecutor({"applied_resolution_x": 1920, "applied_resolution_y": 1080, "applied_format": "PNG"})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    # Invalid cycles_preset normalizes to BALANCED and emits warning in message
    res = await orchestrator.configure_render_settings(
        RenderSettingsVO(
            engine=RenderEngine("CYCLES"),
            cycles_preset="ULTRA_TURBO",
            file_format=ImageFormat("PNG"),
        )
    )
    assert res.success is True  # nosec B101
    assert res.preset_normalized is True  # nosec B101
    assert res.cycles_preset == "Default"  # nosec B101
    assert "warning" in str(res.message).lower()  # nosec B101
    # Quality is set for all image formats except FFMPEG
    assert "if file_format != 'FFMPEG':\n    scene.render.image_settings.quality = quality" in executor.calls[-1]
    # Cycles preset emits _cycles_presets application
    assert "_cycles_presets" in executor.calls[-1]  # nosec B101

    # FFMPEG validation: ffmpeg_format without file_format='FFMPEG' fails
    bad_ffmpeg = await orchestrator.configure_render_settings(
        RenderSettingsVO(file_format=ImageFormat("PNG"), ffmpeg_format="MPEG4")
    )
    assert bad_ffmpeg.success is False  # nosec B101

    # FFMPEG without ffmpeg_video_codec fails
    missing_codec = await orchestrator.configure_render_settings(RenderSettingsVO(file_format=ImageFormat("FFMPEG")))
    assert missing_codec.success is False  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_009_freestyle_missing_view_layer_fails_and_emits_params() -> None:
    executor = _StubCodeExecutor({"view_layer_found": False, "applied_modules": []})
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    res = await orchestrator.configure_freestyle(
        FreestyleVO(
            view_layer_name="MissingLayer",
            modules=("LINES",),
            line_width=2.0,
            color=(0.1, 0.2, 0.3, 1.0),
            stroke_length=5.0,
            module_visibility=80.0,
        )
    )
    assert res.success is False  # nosec B101
    assert "MissingLayer" in str(res.message)  # nosec B101
    assert "use_freestyle" in executor.calls[-1]  # nosec B101
    assert "5.0" in executor.calls[-1]  # nosec B101
    assert "80.0" in executor.calls[-1]  # nosec B101


@pytest.mark.asyncio
async def test_fr_rnd_005_009_executor_exception_paths() -> None:
    executor = _StubCodeExecutor(raise_exc=True)
    orchestrator = create_render_container(code_executor=executor).get_orchestrator()

    r1 = await orchestrator.configure_render_settings(RenderSettingsVO())
    assert r1.success is False
    assert "[execution]" in str(r1.message)

    r2 = await orchestrator.configure_view_layer(ViewLayerVO(view_layer_name="ViewLayer"))
    assert r2.success is False
    assert "[scene_state]" in str(r2.message)

    r3 = await orchestrator.configure_color_management(ColorManagementVO())
    assert r3.success is False
    assert "[execution]" in str(r3.message)

    r4 = await orchestrator.bake_objects(BakeVO(target_objects=("Cube",), image_name="BakedImg"))
    assert r4.success is False
    assert "[execution]" in str(r4.message)

    r5 = await orchestrator.configure_freestyle(FreestyleVO(view_layer_name="ViewLayer"))
    assert r5.success is False
    assert "[execution]" in str(r5.message)
