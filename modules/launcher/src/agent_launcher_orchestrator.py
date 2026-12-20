"""Launcher feature orchestrator implementing LauncherOperateAggregate.

FR-LAU-001: Locate and Register Application — locate() finds Blender executable path
FR-LAU-002: Launch Application — launch() spawns Blender process with mode configuration
FR-LAU-003: Shut Down Application — shutdown() terminates Blender gracefully
FR-LAU-004: Check Runtime Status — status() returns current runtime state
FR-LAU-005: Persist Runtime State — persist() saves runtime state to registry

Coordinates the 5 launcher operations through the individual capability
protocols. Implements LauncherOperateAggregate.

Orchestration only — no business logic; depends on individual capability
protocols. Wires the shared IRuntimeStatusProtocol into the launcher and
shutdown capabilities so status is consistent across operations.
"""

from __future__ import annotations

import logging
import time

from modules.launcher.src.contract_launcher_operate_aggregate import ILauncherOperateAggregate
from modules.launcher.src.contract_launcher_protocol import (
    ILaunchProtocol,
    ILocateRegisterProtocol,
    IPersistStateProtocol,
    IRuntimeStatusProtocol,
    IShutdownProtocol,
)
from modules.launcher.src.taxonomy_launcher_vo import (
    LauncherConfigVO,
    LaunchOutcomeVO,
    LaunchRequestVO,
    PersistenceOutcomeVO,
    ProbeDepth,
    RegistrationOutcomeVO,
    RuntimeState,
    RuntimeStateVO,
    RuntimeStatusVO,
    ShutdownOutcomeVO,
)
from modules.shared.src.taxonomy_core_vo import FilePath

logger = logging.getLogger("BlenderMCPServer")


class LauncherOrchestrator(ILauncherOperateAggregate):
    """Orchestrates launcher operations through 5 individual capability protocols."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        locate_register_cap: ILocateRegisterProtocol,
        launch_cap: ILaunchProtocol,
        shutdown_cap: IShutdownProtocol,
        status_cap: IRuntimeStatusProtocol,
        persist_cap: IPersistStateProtocol,
    ) -> None:
        self._locate = locate_register_cap
        self._launch = launch_cap
        self._shutdown = shutdown_cap
        self._status = status_cap
        self._persist = persist_cap

    # ─── Block 2: Module Contract ───
    def launch(self, request: LaunchRequestVO) -> LaunchOutcomeVO:
        """Delegate raw launch to the capabilities layer without persisting state."""
        return self._launch.launch(request)

    def load(self) -> RuntimeStateVO | None:
        """Delegate state load to the capabilities layer."""
        return self._persist.load()

    def launch_and_verify(self, request: LaunchRequestVO | None = None) -> LaunchOutcomeVO:
        """FR-LAU-002: Launch Blender and persist process state for later status/shutdown calls."""
        req = request or LaunchRequestVO()
        logger.info("Orchestrating launch_and_verify (mode=%s)", req.mode.value)
        outcome = self._launch.launch(req)
        if outcome.success and outcome.process_id is not None:
            previous = self._persist.load()
            self._persist.persist(
                RuntimeStateVO(
                    executable_path=previous.executable_path if previous is not None else "",
                    process_id=outcome.process_id,
                    launch_timestamp=time.time(),
                    bridge_endpoint=outcome.bridge_endpoint,
                    last_status=RuntimeState.RUNNING_READY if outcome.ready else RuntimeState.STARTING,
                )
            )
        return outcome

    def locate_and_register(self, config: LauncherConfigVO, override: FilePath | None = None) -> RegistrationOutcomeVO:
        """Delegate executable location/registration to the capabilities layer."""
        logger.info("Orchestrating locate_and_register")
        return self._locate.locate_and_register(config, override)

    def shutdown(self, force: bool = False, allow_escalation: bool = True) -> ShutdownOutcomeVO:
        """Delegate shutdown and persist the terminal runtime state."""
        logger.info("Orchestrating shutdown (force=%s)", force)
        outcome = self._shutdown.shutdown(force, allow_escalation)
        if outcome.success:
            previous = self._persist.load()
            self._persist.persist(
                RuntimeStateVO(
                    executable_path=previous.executable_path if previous is not None else "",
                    process_id=None,
                    launch_timestamp=previous.launch_timestamp if previous is not None else 0.0,
                    bridge_endpoint=previous.bridge_endpoint if previous is not None else None,
                    last_status=outcome.final_state,
                )
            )
        return outcome

    def check_status(self, depth: ProbeDepth = ProbeDepth.LIGHTWEIGHT) -> RuntimeStatusVO:
        """Delegate status check to the capabilities layer."""
        return self._status.check_status(depth)

    def persist(self, state: RuntimeStateVO) -> PersistenceOutcomeVO:
        """Delegate state persistence to the capabilities layer."""
        return self._persist.persist(state)

    # ─── Block 3: Module Helpers ───
    @property
    def status(self) -> IRuntimeStatusProtocol:
        """Expose the status capability for health composition consumers."""
        return self._status
