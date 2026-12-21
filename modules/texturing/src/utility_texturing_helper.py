"""Utility helpers for texturing bounds validation and result parsing."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping

from modules.texturing.src.taxonomy_texturing_constant import (
    MAX_IMAGE_DIM,
    MAX_NAME_LEN,
    MIN_IMAGE_DIM,
    MIN_NAME_LEN,
    VALID_COLOR_SPACES,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    ImageStateVO,
    TexturingMutationVO,
)


def bounded_name(name: str, field_name: str = "name") -> str:
    """Validate and strip a Blender data-block name."""
    bounded = str(name).strip()
    if not MIN_NAME_LEN <= len(bounded) <= MAX_NAME_LEN:
        raise ValueError(f"{field_name} must be {MIN_NAME_LEN}-{MAX_NAME_LEN} characters")
    return bounded


def bounded_dims(width: int, height: int) -> tuple[int, int]:
    """Validate image dimensions are within 1..16384 px."""
    w, h = int(width), int(height)
    if not MIN_IMAGE_DIM <= w <= MAX_IMAGE_DIM or not MIN_IMAGE_DIM <= h <= MAX_IMAGE_DIM:
        raise ValueError(f"image dimensions must be between {MIN_IMAGE_DIM} and {MAX_IMAGE_DIM} px")
    return w, h


def bounded_int(value: int, low: int, high: int, field_name: str) -> int:
    """Validate an integer parameter is within [low, high]."""
    num = int(value)
    if not low <= num <= high:
        raise ValueError(f"{field_name} must be between {low} and {high}")
    return num


def bounded_float(value: float, low: float, high: float, field_name: str) -> float:
    """Validate a finite float parameter is within [low, high]."""
    num = float(value)
    if not math.isfinite(num) or not low <= num <= high:
        raise ValueError(f"{field_name} must be between {low} and {high}")
    return num


def validate_rgba(color: tuple[float, float, float, float]) -> None:
    """Validate a 4-tuple RGBA color with channels in 0.0..1.0."""
    if len(color) != 4:
        raise ValueError("color must be a 4-tuple RGBA")
    for channel in color:
        val = float(channel)
        if not math.isfinite(val) or not 0.0 <= val <= 1.0:
            raise ValueError(f"RGBA channel {channel} out of range 0.0..1.0")


def parse_image_state(result: Mapping[str, object], name: str) -> ImageStateVO:
    """Parse gateway result mapping into ImageStateVO."""
    color_space = str(result.get("color_space") or "sRGB")
    raw_width = result.get("width")
    raw_height = result.get("height")
    raw_channels = result.get("channels")
    return ImageStateVO(
        name=str(result.get("name") or name),
        width=int(raw_width) if isinstance(raw_width, (int, float, str)) else 0,
        height=int(raw_height) if isinstance(raw_height, (int, float, str)) else 0,
        channels=int(raw_channels) if isinstance(raw_channels, (int, float, str)) else 4,
        color_space=color_space if color_space in VALID_COLOR_SPACES else "sRGB",
        changed=bool(result.get("changed", True)),
        message=str(result.get("message", "")),
    )


def parse_mutation(
    result: Mapping[str, object],
    target_name: str,
    reference: str | None = None,
) -> TexturingMutationVO:
    """Parse gateway result mapping into TexturingMutationVO."""
    raw_ref = result.get("reference")
    return TexturingMutationVO(
        changed=bool(result.get("changed", True)),
        target_name=str(result.get("target_name") or target_name),
        reference=str(raw_ref) if raw_ref is not None else reference,
        message=str(result.get("message", "")),
    )


def build_image_code(
    operation: str,
    *,
    name: str,
    filepath: str | None,
    width: int | None = None,
    height: int | None = None,
    color_space: str | None = None,
) -> str:
    """Build Blender Python code for image creation or file opening."""
    if color_space and color_space not in VALID_COLOR_SPACES:
        raise ValueError(f"Unsupported color space: {color_space}")
    if operation == "CREATE":
        body = """
image = bpy.data.images.new(name, __WIDTH__, __HEIGHT__, alpha=True, floats=False)
if __COLOR_SPACE__:
    image.colorspace_settings.name = __COLOR_SPACE__
"""
    else:
        # OPEN: create a placeholder image only when the data-block does not yet exist.
        # When the image already exists, preserve its existing `source` and `file_format`
        # so we don't clobber a non-file-backed image's state.
        body = """
if not bpy.data.images.get(name):
    image = bpy.data.images.new(name, __WIDTH__ or 1024, __HEIGHT__ or 1024)
image.filepath = __FILEPATH__
if __FILEPATH__:
    image.source = "FILE"
    image.file_format = __FILE_FORMAT__
    image.reload()
"""
    code = (
        """
import bpy
import os
name = __NAME__
"""
        + body
        + """
result = {"changed": True, "name": image.name, "width": image.size[0], "height": image.size[1],
          "channels": image.channels, "color_space": getattr(image.colorspace_settings, "name", "sRGB"),
          "message": "Image created"}
"""
    )
    # Default to 1024 when width/height are omitted so generated code never embeds a null
    # token that is truthy in Python (and therefore breaks the `__WIDTH__ or 1024` guard).
    effective_width = width if width is not None else 1024
    effective_height = height if height is not None else 1024
    file_format = "PNG" if not (filepath or "").lower().endswith((".jpg", ".jpeg")) else "JPEG"
    for token, value in {
        "__NAME__": name,
        "__WIDTH__": effective_width,
        "__HEIGHT__": effective_height,
        "__COLOR_SPACE__": color_space,
        "__FILEPATH__": filepath,
        "__FILE_FORMAT__": file_format,
    }.items():
        code = code.replace(token, json.dumps(value))
    return code
