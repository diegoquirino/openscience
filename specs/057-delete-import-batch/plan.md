# Plan: 057-delete-import-batch

**Branch**: `cursor/delete-import-batch-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Admin DELETE of a confirmed import batch with full cascade of study rows for that batch (including classifications). Version **0.57.0** + clean staging.

## Technical approach

| Area | Change |
|---|---|
| Persistence | `ImportBatchRepository.deleteCascade(batchId)` ordered SQL deletes |
| Domain | `BatchImportService.delete(id)` |
| API | `DELETE /api/v1/batches/{id}` → 204; HAL DELETE affordance on batch |
| Admin UI | Previous-imports row: Delete → confirm panel → call DELETE |
| Tests | ImportBatchTest (or dedicated) cascade + access |
| Version | `0.57.0` / `0.57.0+dev` |

## Out of scope

- Deleting participants; rewriting remaining `queue_position` values; cloud / 1.0.
