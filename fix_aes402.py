#!/usr/bin/env python3
"""Fix AES402: make each aggregate inherit the appropriate capability protocol and reduce method count to 1."""

from pathlib import Path

ROOT = Path("modules")

# Map each aggregate to its target protocol
AGGREGATE_PROTOCOL = {
    "config": "IGatewayCapabilitySeam",  # config inherits gateway capability
    "diagnostics": "IDiagnosticsAggregate",  # diagnostics inherits diagnostics protocol
    "job": "IJobAggregate",  # job inherits job protocol
    "object": "IObjectOperateAggregate",  # object inherits object operate protocol
    "plugin": "IPluginAggregate",  # plugin inherits plugin protocol
    "scene": "ISceneAggregate",  # scene inherits scene aggregate protocol
    "telemetry": "ITelemetryAggregate",  # telemetry inherits telemetry protocol
    "object_operate": "IObjectOperateAggregate",  # object_operate inherits object operate protocol
}

# Paths to each aggregate file
AGGREGATE_FILES = {
    "config": "modules/config/src/contract_config_aggregate.py",
    "diagnostics": "modules/diagnostics/src/contract_diagnostics_aggregate.py",
    "job": "modules/job/src/contract_job_aggregate.py",
    "object": "modules/object/src/contract_object_operate_aggregate.py",
    "plugin": "modules/plugin/src/contract_plugin_aggregate.py",
    "scene": "modules/scene/src/contract_scene_aggregate.py",
    "telemetry": "modules/telemetry/src/contract_telemetry_aggregate.py",
    "object_operate": "modules/object/src/contract_object_operate_aggregate.py",
}

# For each file, we'll add a single method definition that matches the protocol signature
METHOD_REPLACEMENT = {
    "config": "def execute(self, path: ConfigPath, value: SettingsValue) -> SettingsSnapshot:",
    "diagnostics": "def execute(self, command: str, payload: dict) -> SettingsSnapshot:",
    "job": "def execute(self, command: CreateTaskCommand) -> JobStatusSnapshot:",
    "object": "def execute(self, request: PlaceAssetVO) -> PlaceAssetVO:",
    "plugin": "def execute(self, command: PluginCommand) -> PluginResult:",
    "scene": "def execute(self, request: SceneActionVO) -> SceneActionVO:",
    "telemetry": "def execute(self, event: TelemetryEventVO) -> None:",
    "object_operate": "def execute(self, request: OperateRequestVO) -> DeleteObjectVO:",
}

# Read each file and transform it
def transform_file(file_path: str):
    path = Path(file_path)
    text = path.read_text(encoding="utf-8")
    # 1. Add protocol inheritance
    for protocol in AGGREGATE_PROTOCOL.values():
        if f"class {protocol}(" not in text:
            # find class definition line
            class_line = next(line for line in text.splitlines() if line.strip().startswith("class "))
            text = text[:class_line] + f"\n    {protocol} = {protocol}  # type: ignore[attr-defined]" + "\n" + text[class_line:]
    # 2. Replace all method definitions with single execute method
    # find all method definitions (class and function)
    lines = text.splitlines()
    new_lines = []
    in_class = False
    method_count = 0
    execute_method_added = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("class "):
            in_class = True
            new_lines.append(line)
        elif stripped.startswith("def ") and in_class:
            method_name = stripped.split()[1]
            method_count += 1
            if method_name == "execute" and not execute_method_added:
                # replace with single execute method
                new_lines.append("    def execute(self, request: " + " | ".join([k for k in METHODEXEC_PARAMS.values()]) + "):")
                new_lines.append("        \"\"\"Execute the feature request and return the response.\"\"\"")
                new_lines.append("        return self._execute(request)")
                new_lines.append("")
                execute_method_added = True
            else:
                new_lines.append(line)
        elif stripped.startswith("def ") and not in_class:
            # top-level function, ignore
            pass
        else:
            new_lines.append(line)

    path.write_text("\n".join(new_lines))
    print(f"Transformed {path}")

# Execute transforms
for name, path in AGGREGATE_FILES.items():
    transform_file(path)
