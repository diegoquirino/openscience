# Feature Specification: Recalculate unlabeled items into new block sizes

**Feature Branch**: `cursor/study-open-gate-a4fd` (Spec Kit **059**)

**Created**: 2026-12-18

**Status**: Complete

**Input**: When the administrator changes the maximum items per rater (`block_size`), the UI MUST offer an option to **recalculate blocks/tasks for items that still have zero classifications** (no `response` row, draft or final). Items with at least one classification stay in their current blocks (compacted). Version **0.59.0**.

**Depends on**: 054, 005, 007, 057

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Spec 054 PUT block-size | Updates `config.block_size` only; existing blocks unchanged | No redistribute option |
| Admin `/admin/block-size` | Radios + Save | No “recalculate unlabeled” choice |
| Import `BlockPlan` | Chunks included rows by `block_size` | Reuse for unlabeled redistribution |

## User Scenarios

### US1 - Save without recalculate (P1)

1. Given existing blocks, When the administrator saves a new size with recalculate off, Then only `config.block_size` changes (054 behaviour).

### US2 - Recalculate unlabeled items (P1)

1. Given a batch with blocks where some items have responses and others have none, When they save with recalculate on, Then:
   - items with ≥1 response stay in their block; positions are compacted 1…n; `block.size` matches;
   - items with 0 responses are removed from old blocks and re-chunked with `BlockPlan` under the **new** size (order preserved within each `batch_id` by previous block number then position);
   - each new chunk becomes a new block of that batch with two free tasks appended to the queue.
2. Given a block whose items all have 0 responses (including a reserved task with no drafts), When recalculate runs, Then that block and its tasks are removed and its items are redistributed.
3. Given no unlabeled items, When recalculate is requested, Then the size is still saved and the operation reports zero moved items (no error).

### US3 - Safety (P2)

1. Given recalculate, When any item keeps a response, Then that response’s `item_id` / `task_id` remain valid (frozen items never leave a block that still has them; empty blocks only deleted when they have no responses).
2. Given a visitor or participant, When PUT includes recalculate, Then 401/403 as for other admin routes.

## Requirements

- **FR-001**: Extend PUT `/api/v1/administrator/block-size` body with optional `recalculateUnlabeled` (boolean, default false). Response MAY include `recalculatedItemCount` / `createdBlockCount` when true.
- **FR-002**: Recalculate runs in one transaction after persisting the new `block_size`.
- **FR-003**: “Unlabeled” = item with `COUNT(response) = 0`. Draft counts as a classification.
- **FR-004**: Admin UI: checkbox or confirm step “Recalculate unlabeled items into new blocks” shown when saving a changed size (or always available); i18n; update intro copy (054 said existing blocks are never resized).
- **FR-005**: App version **0.59.0**; 1.0 gated; no cloud; clean local staging on 8080 after this slice.

## Success Criteria

- **SC-001**: API test: import, label some items, change size with recalculate, assert frozen blocks compacted and unlabeled re-blocked at new size.
- **SC-002**: ROADMAP 059 Complete; staging wiped and rebuilt on 8080 for manual test.

## Assumptions

- Queue position gaps after deleting empty blocks are acceptable (same as 057).
- Recalculate does not merge across `import_batch` boundaries.
- Spec 042 (one block per system per rater) is unchanged; redistribution keeps the previous global order within each batch (does not re-sort by system).
