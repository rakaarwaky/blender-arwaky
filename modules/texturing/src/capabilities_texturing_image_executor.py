"""Capability: Texturing image executor.

FR-Texturing-001: Image management.
Delegates Blender execution to the injected gateway and validates external
file paths through the security module's IValidatePathProtocol before open.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.security.src.contract_security_protocol import IValidatePathProtocol
from modules.security.src.taxonomy_security_vo import AccessMode, PathValidationVO
from modules.texturing.src.contract_texturing_protocol import ITexturingImageProtocol
from modules.texturing.src.taxonomy_texturing_constant import VALID_IMAGE_TRANSFORM_OPS
from modules.texturing.src.taxonomy_texturing_vo import (
    ImageManagementRequestVO,
    ImageStateVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_dims,
    bounded_name,
    build_image_code,
    parse_image_state,
)


class TexturingImageExecutor(ITexturingImageProtocol):
    """Image capability with explicit dimension, color space, and path bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: Any,
        security_validator: IValidatePathProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._security_validator = security_validator

    # ─── Block 2: Module Contract ───
    async def create_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        name = bounded_name(request.name, "image name")
        width, height = bounded_dims(request.width, request.height)
        code = build_image_code(
            "CREATE",
            name=name,
            filepath=None,
            width=width,
            height=height,
            color_space=request.color_space,
        )
        result = await self._execute(code)
        return parse_image_state(result, name)

    async def open_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        name = bounded_name(request.name, "image name")
        filepath = request.filepath or ""
        if not filepath:
            raise ValueError("filepath is required to open an image")
        await self._validate_path(filepath, AccessMode.READ)
        width, height = bounded_dims(request.width, request.height)
        code = build_image_code("OPEN", name=name, filepath=filepath, width=width, height=height)
        result = await self._execute(code)
        return parse_image_state(result, name)

    async def resize_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        name = bounded_name(request.name, "image name")
        width, height = bounded_dims(request.width, request.height)
        # Inline snippet tokens are substituted with json-serialized values; the `or 1024`
        # fallback in the generated code is only reached when the caller explicitly omits
        # width/height on a non-file image, in which case `null` (truthy) would be used.
        code = """
import bpy
image = bpy.data.images.get(__NAME__)
if image is None:
    raise ValueError("Image not found")
image.scale(__WIDTH__, __HEIGHT__)
result = {"changed": True, "name": image.name, "width": image.size[0], "height": image.size[1],
          "channels": image.channels, "color_space": getattr(image.colorspace_settings, "name", "sRGB"),
          "message": "Image resized"}
""".replace("__NAME__", json.dumps(name))
        for token, value in {"__WIDTH__": width, "__HEIGHT__": height}.items():
            code = code.replace(token, str(value))
        result = await self._execute(code)
        return parse_image_state(result, name)

    async def reload_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        name = bounded_name(request.name, "image name")
        code = """
import bpy
image = bpy.data.images.get(__NAME__)
if image is None:
    raise ValueError("Image not found")
if image.source == "FILE":
    image.reload()
result = {"changed": True, "name": image.name, "width": image.size[0], "height": image.size[1],
          "channels": image.channels, "color_space": getattr(image.colorspace_settings, "name", "sRGB"),
          "message": "Image reloaded"}
""".replace("__NAME__", json.dumps(name))
        result = await self._execute(code)
        return parse_image_state(result, name)

    async def transform_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        name = bounded_name(request.name, "image name")
        operation = str(request.operation).upper()
        if operation not in VALID_IMAGE_TRANSFORM_OPS:
            raise ValueError(f"Unsupported image transform operation: {request.operation}")
        code = """
import bpy
image = bpy.data.images.get(__NAME__)
if image is None:
    raise ValueError("Image not found")
if __OPERATION__ == "FLIP_HORIZONTAL":
    image.flip("X")
elif __OPERATION__ == "FLIP_VERTICAL":
    image.flip("Y")
else:
    image.invert("RGB")
result = {"changed": True, "name": image.name, "width": image.size[0], "height": image.size[1],
          "channels": image.channels, "color_space": getattr(image.colorspace_settings, "name", "sRGB"),
          "message": "Image transformed"}
""".replace("__NAME__", json.dumps(name))
        code = code.replace("__OPERATION__", json.dumps(operation))
        result = await self._execute(code)
        return parse_image_state(result, name)

    # ─── Block 3: Module Helpers ───
    async def _validate_path(self, path: str, access_mode: AccessMode) -> None:
        if self._security_validator is None:
            return
        result = await self._security_validator.validate_path(
            PathValidationVO(target_path=path, access_mode=access_mode)
        )
        if not result.allowed:
            raise ValueError(result.denial_reason or "Path validation denied by security policy")

    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object texturing image result")
