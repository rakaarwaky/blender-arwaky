"""Texturing composition root: wires capabilities to agent orchestrator."""

from __future__ import annotations

from typing import Any

from .agent_texturing_orchestrator import TexturingOrchestrator
from .capabilities_texturing_image_executor import TexturingImageExecutor
from .capabilities_texturing_paint_executor import TexturingPaintExecutor
from .capabilities_texturing_procedural_executor import TexturingProceduralExecutor
from .capabilities_texturing_udim_executor import TexturingUdimExecutor
from .capabilities_texturing_vertex_paint_executor import TexturingVertexPaintExecutor
from .capabilities_texturing_weight_paint_executor import TexturingWeightPaintExecutor


class TexturingContainer:
    """Composition root wiring all six texturing executors into TexturingOrchestrator."""

    def __init__(
        self,
        code_executor: Any,
        security_validator: Any = None,
    ) -> None:
        self.image_executor = TexturingImageExecutor(
            code_executor=code_executor,
            security_validator=security_validator,
        )
        self.paint_executor = TexturingPaintExecutor(code_executor=code_executor)
        self.vertex_paint_executor = TexturingVertexPaintExecutor(code_executor=code_executor)
        self.weight_paint_executor = TexturingWeightPaintExecutor(code_executor=code_executor)
        self.procedural_executor = TexturingProceduralExecutor(code_executor=code_executor)
        self.udim_executor = TexturingUdimExecutor(code_executor=code_executor)
        self.orchestrator = TexturingOrchestrator(
            image=self.image_executor,
            paint=self.paint_executor,
            vertex_paint=self.vertex_paint_executor,
            weight_paint=self.weight_paint_executor,
            procedural=self.procedural_executor,
            udim=self.udim_executor,
        )


def create_texturing_feature(
    code_executor: Any,
    security_validator: Any = None,
) -> TexturingOrchestrator:
    """Construct the texturing feature orchestrator."""
    return TexturingContainer(
        code_executor=code_executor,
        security_validator=security_validator,
    ).orchestrator
