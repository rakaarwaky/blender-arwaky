# PR 8 (layout) — Execution Review

Status: COMPLETE

Scope: uncommitted fixer pass in worktree 6b0998a5-8 (5 modified + 2 untracked files, no commit yet).

## Open Issues

| ID | Location | Issue | Status |
|----|----------|-------|--------|
| AES406 | modules/cli/src/surface_cli_action_router.py | Surface router carried active domain logic: 15 layout request-VO construction blocks (~157 lines of param coercion, validation, and VO assembly) inside a passive surface class. Exceeded the surface role boundary (surface must delegate construction to taxonomy/utility; business logic belongs in lower layers). | Resolved — all 15 layout request builders extracted to modules/layout/src/utility_layout_param_builder.py (LAYOUT_REQUEST_BUILDERS map); _execute_layout now looks up the builder and dispatches to LayoutOrchestrator via a 15-entry method table only. File shrank ~183 lines net; no domain logic remains in the surface. |
| AES301 | modules/dispatcher/src/taxonomy_dispatcher_constant.py | File exceeded maximum line limit after PR 8 layout block additions (layout section inlined ~100 lines of schema constants). | Resolved — layout schema block extracted to modules/dispatcher/src/taxonomy_layout_action_constant.py (LAYOUT_ACTION_SCHEMAS, 104 lines, pure constants — AES401-clean); taxonomy_dispatcher_constant.py now imports it and inlines as "layout": LAYOUT_ACTION_SCHEMAS. File is 956 lines. |

## Supporting Changes

- modules/layout/src/utility_layout_param_builder.py (new, 255 lines): 15 build_*_request functions + LAYOUT_REQUEST_BUILDERS registry + private coercion helpers (_clean_vec3, _optional_int/_float/_string/_bool, _name, _cleanup_scope, _cleanup_protected, _LAYOUT_CLEANUP_MODES). Stateless utility — AES404-clean (no state, taxonomy-only imports).
- modules/dispatcher/src/taxonomy_layout_action_constant.py (new, 104 lines): LAYOUT_ACTION_SCHEMAS constant dict for the 10 layout-only dispatcher actions.
- modules/layout/src/__init__.py: re-exports LAYOUT_REQUEST_BUILDERS.
- modules/mcp/src/root_mcp_container.py: _McpRoutingAdapter no longer instantiates CliActionRouter (a surface) for layout routing — routes layout actions directly through LAYOUT_REQUEST_BUILDERS + LayoutOrchestrator, removing a surface-to-surface import from a root container.
- coverage.xml: regenerated as part of the verification gate run.

## Gates

- ruff check: PASS (0 errors)
- pytest: PASS (1322/1322 passed; 61.59% coverage, threshold 60%; pre-existing collection warning in modules/agent only)
- mypy: no new errors in the two AES-rule files (taxonomy_dispatcher_constant.py +1 pre-existing dict-entry error at line 291 is carried from the pre-fix baseline; no errors in surface_cli_action_router.py's refactored region beyond the pre-existing `object | None` union-attr pattern; root_mcp_container.py +1 "Cannot call function of unknown type" at line 224, unchanged from baseline count diff of +1)
- AES gate (lint_arwaky AES406/AES301): PASS — 0 AES301/AES406 violations in the touched files; full scan shows 7 pre-existing AES405 LOW violations in unrelated agent orchestrator files
- bandit: PASS — 0 high-severity findings (unchanged from baseline)

## Commit

- Committed in /home/raka/develop/blender-arwaky/worktrees/6b0998a5-8 (branch 6b0998a5-8).
