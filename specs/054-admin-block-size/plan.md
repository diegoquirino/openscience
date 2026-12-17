# Plan: 054-admin-block-size

**Branch**: `cursor/admin-labels-preview-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Admin GET/PUT for `config.block_size` with fixed options 5–30 step 5; UI + menu/card. Version **0.54.0**.

## Technical approach

| Area | Change |
|---|---|
| Domain / persistence | `ConfigRepository.updateBlockSize`; validate allowed set in service |
| API | `GET/PUT /api/v1/administrator/block-size`; entry `vd:block-size` |
| Admin UI | `/admin/block-size`; dashboard + hub + shell menu |
| Tests | API round-trip + rejection |
| Version | `0.54.0` (staging wipe after 056) |

## Out of scope

- Rewriting existing blocks; changing 042 one-block-per-system rule; cloud / 1.0.
