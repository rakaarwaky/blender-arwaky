# CONTRIBUTING — Blender Arwaky
## Contribution Overview
Blender Arwaky welcomes contributions that preserve the AES layer boundaries, catalog uniqueness, and CLI/MCP parity. A change is ready to merge when it follows the feature FRD, passes the local quality gates, and keeps the user-facing README concise. Architecture rules live in [ARCHITECTURE.md](ARCHITECTURE.md); business goals and scope live in [PRD.md](PRD.md).
## Contribution Guidelines
### Prerequisites
Use the following development environment:

- Python 3.10 or newer.
- Blender 5.2 LTS or newer for live addon or Blender smoke tests.
- [`uv`](https://docs.astral.sh/uv/).
- Git.
- `pre-commit` when working with local hooks.
### Architecture Rules
Blender Arwaky follows **Agents → Executors → Services (AES)**. Keep dependencies directed toward shared contracts and taxonomy. Do not introduce shortcuts from surface code directly into unrelated feature implementations, and do not add duplicate access paths for an existing action.

The canonical dispatcher catalog defines the public action contract. A new action must be represented once in the catalog, routed through the dispatcher, exposed through the generated CLI, and callable through `execute_command`. The public naming rules are:

| Surface | Naming rule | Example |
|---|---|---|
| CLI | `kebab-case` | `create-primitive` |
| MCP/API | `snake_case` | `create_primitive` |
| MCP registry | Five stable tools only | `execute_command` |

Do not add a universal `run` fallback, feature shortcut, legacy alias, or parallel handler for an action already present in the catalog. Preserve validation, redaction, response envelopes, tracking metadata, and destructive-action confirmation at the shared boundaries.

### Source conventions

Feature code lives under `modules/<feature>/`. Follow the repository's AES naming convention for Python files and keep the `modules/` source tree compliant with `lint-arwaky-cli scan .`. Test directories are an approved naming exception.

Keep public boundaries typed and explicit. Use focused modules for taxonomy, contracts, capabilities, agents, composition, and surfaces. Avoid adding business logic to taxonomy constants or surface registration code.
### Adding or Changing an Action
Before implementation, determine whether the capability belongs to an existing category. Update the canonical action schema, executor/service implementation, dispatcher routing, CLI generation, MCP action handling, and tests as one change. Update user-facing README content only when the capability changes what users can install or do; update this document or the relevant technical document for internal workflow changes.

For a new action, use the naming table above and verify that parameters have explicit types, requiredness, defaults, and validation. Classify and guard mutating behavior, route both surfaces through the same dispatcher contract, and add unit, integration, or contract coverage. Confirm that help output, catalog discovery, and error envelopes remain consistent.
### MPFB2 Provider Boundary
MPFB2 is a character-generation and character-asset provider only. Its supported scope covers phenotype creation, character mutation, system skin, hair and clothing asset loading, asset inspection, and safe character removal. Do not add rigging, pose, or deformation mappings under `plugin/mpfb2/`. A callable MPFB2 rig API is not sufficient evidence for a supported product capability; rigging and pose require a separate Blender capability provider with independent contracts and smoke tests.
### Documentation Policy
Documentation is split by audience:

| Audience | Document | Content |
|---|---|---|
| Users | `README.md` | Installation, client setup, commands, capabilities, limitations, and high-level comparison |
| Developers | `CONTRIBUTING.md` | Setup, architecture, source conventions, tests, quality gates, and PR workflow |
| Maintainers | `ARCHITECTURE.md`, `PRD.md`, `TEST.md`, `CHANGELOG.md` | Detailed design, requirements, verification, and release history |

Do not place internal Python module names, source tree diagrams, test commands, or CI implementation details in the user README. When a user-visible action changes, update the catalog documentation and a concise README entry. When only internal behavior changes, update developer or maintainer documentation instead.
### Repository Map
| Area | Purpose |
|---|---|
| `modules/shared/` | Shared taxonomy, contracts, schemas, security, and dispatcher data |
| `modules/<feature>/` | Feature-specific taxonomy, contracts, capabilities, agents, composition, and tests |
| `modules/cli/` | CLI surface and CLI contract tests |
| `modules/mcp/` | Five-tool MCP surface and protocol tests |
| `modules/root_cli_main_entry.py` | CLI composition and generated action parser |
| `blender_mcp_addon/` | Blender runtime addon and addon tests |
| `scripts/` | Build, CI, installation, and runtime helpers |
| `.github/` | Continuous integration and repository automation |
## Workflow

| Step | Action | Detail |
| --- | --- | --- |
| 1 | Fork / Branch | `feat/<short-description>` |
| 2 | Implement | Follow FRD spec, write tests |
| 3 | Self-review | Check against acceptance criteria in PRD |
| 4 | Submit PR | Link to BACKLOG ID, describe what changed |
| 5 | Review | Confirm AES boundaries, catalog uniqueness, CLI/MCP parity |
| 6 | Merge | Merge into `develop` |
### Development Setup
```bash
git clone https://github.com/rakaarwaky/blender-arwaky.git
cd blender-arwaky
uv sync --dev
pre-commit install
```

Create a feature branch from `develop`:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feat/short-description
```
### Testing and Quality Gates
Run focused tests during development:

```bash
uv run pytest modules/<feature>/tests -q
uv run pytest -m unit -q
uv run pytest -m integration -q
```

Run the full local gate before opening a pull request:

```bash
uv run pytest -q
uv run ruff check modules
uv run ruff format --check modules
python -m compileall -q modules blender_mcp_addon
uv run bandit -r modules -x '*/tests/*' -ll -ii
lint-arwaky-cli scan .
bash scripts/ci.sh
```

The blocking CI workflow verifies lint and syntax, Python 3.10–3.13 tests, Bandit, AES architecture scanning, integration contracts, Codacy, and distributable artifacts. Do not open or merge a pull request with a known failing gate. Clean generated files such as coverage reports, build directories, and caches before committing.

For live Blender validation, install the generated addon package, start Blender with the addon enabled, and verify the relevant MCP or CLI action against a disposable scene. Record environment-specific limitations in the owning test or technical document rather than in the user README.

Plugin providers must declare capabilities independently from runtime availability. Installation and activation are lifecycle state, not capability declaration. The shared plugin registry rejects duplicate provider IDs, duplicate capability declarations, and capability collisions. The orchestrator must block execution for providers that are unavailable, merely installed, or incompatible; only enabled and compatible providers may execute operations. Package lifecycle commands must preserve path and archive security and should be idempotent where the runtime can verify the existing state.

Every new provider must pass the plugin conformance tests for discovery, health state normalization, capability registration, lifecycle execution guards, unsupported actions, and repeated install/remove behavior. Provider-specific implementation belongs under `plugin/<provider-name>/`; generic contracts and orchestration belong under `modules/plugin/` and must remain free of provider-specific imports.
## Commit Convention

| Type | Usage | Example |
| --- | --- | --- |
| `feat` | New feature | `feat: add a canonical Blender action` |
| `fix` | Bug fix | `fix: correct dispatcher validation` |
| `docs` | Documentation only | `docs: clarify user installation` |
| `test` | Adding/updating tests | `test: add catalog contract tests` |
| `refactor` | Code refactor, no behaviour change | `refactor: move validation to capabilities` |
| `chore` | Maintenance, deps, config | `chore: bump dependencies` |


Use [Conventional Commits](https://www.conventionalcommits.org/):
Push the feature branch and open a pull request against `develop`:

### Questions and Support
For design questions, open a [GitHub Discussion](https://github.com/rakaarwaky/blender-arwaky/discussions). For bugs, provide a minimal reproduction, Blender version, Python version, command or MCP action, expected behavior, actual behavior, and the relevant test or log output.
## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](PRD.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](ARCHITECTURE.md) |
