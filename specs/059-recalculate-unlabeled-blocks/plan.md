# Plan: 059-recalculate-unlabeled-blocks

**Branch**: `cursor/study-open-gate-a4fd` | **Date**: 2026-12-18 | **Spec**: [spec.md](./spec.md)

## Summary

Optional recalculate on block-size save: redistribute items with zero responses into new blocks of the new size. Version **0.59.0** + clean staging.

## Technical approach

| Area | Change |
|---|---|
| Domain | `BlockRecalculateService` (or extend `BlockSizeService`): per batch, compact frozen items, delete empty blocks/tasks, `BlockPlan` + new blocks/tasks for movable items |
| Persistence | Queries for unlabeled item ids; update `item.block_id`/`position`; update/delete `block`; delete `task` for emptied blocks; insert new blocks/tasks |
| API | `BlockSizeRequest.recalculateUnlabeled`; response counts |
| Admin UI | Checkbox on `/admin/block-size`; i18n; intro text |
| Tests | API integration with import + responses |
| Version | `0.59.0` / wipe staging 8080 |

## Out of scope

- Cross-batch merge; rewriting labeled items; cloud / 1.0.
