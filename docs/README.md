# Documentation Map

This directory separates the **official Blender Python API snapshot** from documentation authored for Blender Arwaky. The separation prevents upstream reference material from being mixed with project decisions, implementation plans, audits, and evidence.

## Directory taxonomy


| Path                                           | Scope                                                                                                                          | Intended reader                                      |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- |
| [`blender-python/`](reference/blender-python/) | Offline Blender 5.2 Python API snapshot, including `bpy`, `bmesh`, `gpu`, `mathutils`, and the upstream guides and index pages | Developers who need exact Blender Python API details |
| [`research/`](project/research/)               | Competitor, provider, runtime, and external-source research                                                                    | Maintainers and feature owners                       |
| [`testing/`](project/testing/)                 | End-to-end and integration test reports                                                                                        | Developers and CI reviewers                          |
| [`plugins/`](project/plugins/)                 | MPFB2 plugin framework plans and provider-specific audits                                                                      | Plugin and integration developers                    |
| [`rigging/`](project/rigging/)                 | Native MPFB2–Rigify findings, deformation validation, and visual evidence references                                           | Rigging and character-integration developers         |

## Maintenance rules

New Blender API snapshots belong under `blender-python/<version-or-source>/` when more than one upstream version is retained. New Arwaky documentation must be placed in the narrowest applicable `project/` category. Temporary PR bodies, generated reports, and one-off terminal output must not be committed under `docs/`.