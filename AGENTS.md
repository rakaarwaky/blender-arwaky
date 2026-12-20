---
trigger: always
description: "Operational contract, runtime environment, workspace structure, and CI gates for AI agents working in Blender Arwaky."
---

# AGENTS — blender-arwaky

## Agent Overview

AI agents working in this workspace must follow the AES vertical-slicing architecture under `modules/`, keep dependencies directed toward `modules/shared/` contracts and taxonomy, and preserve CLI/MCP parity through the canonical `modules/dispatcher/` catalog. `blender_mcp_addon/` runs inside Blender 5.2+ LTS over the local TCP bridge (default port `9876`), while `plugin/` hosts Blender-side provider integrations such as MPFB2 and Rigify. `ARCHITECTURE.md` wins on layer ambiguity, and all CI gates (`ruff`, `compileall`, `bandit`, `lint-arwaky-cli scan .`, and `pytest`) must pass before any change is considered complete.

## Runtime

| Aspect          | Detail                                                         |
|-----------------|----------------------------------------------------------------|
| Language        | Python >=3.10 (pinned 3.13.2 via `.python-version`)            |
| Environment     | `uv` virtual environment (`.venv/`)                            |
| Artifacts       | `dist/python/`, `dist/blender_mcp_addon.zip`, `htmlcov/`, `coverage.xml` |
| Package Manager | `uv`, with `uv.lock`                                           |
| Version Probe   | `uv run python --version`                                      |
| Setup           | `uv sync --locked --all-extras`                                |
| Activation      | `source .venv/bin/activate` (optional; prefer `uv run`)        |

## Project Structure

```text
.
├── modules/                 # AES workspace members (features, surfaces, shared)
│   ├── shared/              # shared kernel: cross-feature taxonomy, utilities, and data contracts
│   ├── config/              # feature: deterministic configuration resolution (file, env, defaults)
│   ├── security/            # feature: path traversal, code injection, and secret redaction guards
│   ├── plugin/              # feature: Blender plugin lifecycle and provider management
│   ├── job/                 # feature: background job tracking, progress, cancellation, and cleanup
│   ├── launcher/            # feature: Blender process launching and bridge readiness
│   ├── diagnostics/         # feature: health checks and environment diagnostics
│   ├── dispatcher/          # feature: canonical action catalog and command routing
│   ├── gateway/             # feature: Blender TCP bridge client and request/response envelope
│   ├── object/              # feature: Blender object creation, transforms, and inspection
│   ├── scene/               # feature/surface: scene management and surface contracts
│   ├── asset/               # feature: external and local asset search and import
│   ├── render/              # feature: headless and interactive rendering operations
│   ├── cli/                 # surface: generated CLI (blender-arwaky, ba)
│   ├── mcp/                 # surface: MCP server (blender-mcp, execute_command)
│   ├── animation/           # feature: keyframe and timeline animation operations
│   ├── compositor/          # feature: compositor node graph operations
│   ├── geometry/            # feature: geometry nodes operations
│   ├── mesh/                # feature: mesh editing and topology operations
│   ├── physics/             # feature: physics simulation setup and baking
│   ├── rigging/             # feature: armature and rigging operations
│   ├── vse/                 # feature: video sequence editor operations
│   └── telemetry/           # feature: metrics, audit events, and structured logging
├── blender_mcp_addon/       # Blender 5.2+ LTS addon package (TCP bridge server)
├── plugin/                  # Blender-side provider integrations (MPFB2, Rigify)
├── scripts/                 # build, install, and Blender automation scripts
├── docs/                    # research notes and supplementary documentation
├── pyproject.toml           # project metadata, dependencies, Ruff, and pytest config
├── uv.lock                  # locked dependency graph
├── lint_arwaky.config.yaml  # AES architecture scanner configuration
├── AGENTS.md                # this file
├── PRD.md                   # product requirements and dependency order (root)
├── ROADMAP.md               # PR segment roadmap and status (root)
├── ARCHITECTURE.md          # AES layer boundaries and rule index
├── CONTRIBUTING.md          # contribution workflow and conventions
└── README.md                # installation, quick start, and CLI/MCP usage
```

## Commands

| Category           | Command | Scope | CI Gate |
|--------------------|---------|-------|---------|
| Test (all)         | `uv run pytest -q --tb=short` | All | ci.yml: Test |
| Test (unit)        | `uv run pytest --no-cov -q --tb=short modules/<feature>/tests` | One unit | ci.yml: Test |
| Test (file)        | `uv run pytest --no-cov -q --tb=short <path/to/test_file.py>` | One file | ci.yml: Test |
| Test (integration) | `uv run pytest --no-cov -q --tb=short modules/cli/tests/unit_cli_dispatch_integration.py modules/cli/tests/unit_cli_frd_subcommands.py modules/mcp/tests/unit_issue198_runtime.py modules/asset/tests/unit_asset_provider_connection.py modules/launcher/tests/unit_launcher_business_logic_fixes.py` | Cross-feature | ci.yml: Integration contract tests |
| Lint               | `uv run ruff check modules` | `modules/` | ci.yml: Lint and syntax validation |
| Format             | `uv run ruff format --check modules` | `modules/` | ci.yml: Lint and syntax validation |
| Syntax Check       | `python -m compileall -q modules blender_mcp_addon` | `modules/` & addon | ci.yml: Lint and syntax validation |
| Security Scan      | `uv run bandit -r modules -x '*/tests/*' -ll -ii` | `modules/` | ci.yml: Lint and syntax validation |
| Type Check         | `uv run mypy` | `modules/` & addon | Advisory (`mypy.ini`) |
| Arch Scan          | `lint-arwaky-cli scan .` | All | ci.yml: AES architecture (lint-arwaky) |
| Package (addon)    | `uv run python scripts/build/build_addon_package.py` | Addon | ci.yml: Build and verify distributable artifacts |
| Package (python)   | `uv build --out-dir dist/python` | Python | ci.yml: Build and verify distributable artifacts |

## Reference

| Artifact     | Purpose                                    | Link |
|--------------|--------------------------------------------|------|
| README       | What the tool does, every command, install | [README.md](README.md) |
| CONTRIBUTING | Branch, commit, and PR conventions         | [CONTRIBUTING.md](CONTRIBUTING.md) |
| ARCHITECTURE | Layer contract for every module            | [ARCHITECTURE.md](ARCHITECTURE.md) |
| ROADMAP      | What ships next, in order                  | [ROADMAP.md](ROADMAP.md) |
| PRD          | What the product does and why              | [PRD.md](PRD.md) |
