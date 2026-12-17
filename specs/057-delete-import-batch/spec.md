# Feature Specification: Delete an import batch and its classifications

**Feature Branch**: `cursor/delete-import-batch-a4fd` (Spec Kit **057**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: The administrator MUST be able to **delete a confirmed import** (batch). Deletion MUST remove that batch’s items, blocks, tasks and **all classification responses** (draft and final) tied to those tasks/items. Participants and other batches stay. Version **0.57.0**.

**Depends on**: 005, 007, 009, 010

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Import UI | Preview/confirm + “Previous imports” list | No delete |
| `DELETE /batches/{id}` | Absent | Need destructive admin action |
| Cascade | FKs without `ON DELETE CASCADE` | Explicit ordered deletes required |
| Spec 005 note | “clear the database and import again” before collection | Safer: remove one batch in-app |

## User Scenarios

### US1 - Administrator deletes a batch (P1)

1. Given at least one confirmed import, When the administrator opens Import, Then each row in Previous imports offers Delete.
2. Given they choose Delete, When the confirmation step is shown, Then it states that items, blocks, tasks and all labels for that import will be removed permanently.
3. Given they confirm, When the API succeeds, Then the batch disappears from the list and from GET `/batches/{id}` (404).

### US2 - Classifications of that import are gone (P1)

1. Given raters completed tasks of batch A, When batch A is deleted, Then no `response` rows remain for that batch’s items/tasks; exports and label preview no longer show those items.
2. Given batch B still exists, When A is deleted, Then B’s items, tasks and responses are unchanged.
3. Given a reserved (in-progress) task of A, When A is deleted, Then that reservation disappears with the task (no orphaned task row).

### US3 - Unknown batch (P2)

1. Given an unknown id, When DELETE is called, Then the API answers 404.
2. Given a visitor or participant, When DELETE is called, Then 401/403 as for other admin batch routes.

## Requirements

- **FR-001**: `DELETE /api/v1/batches/{id}` (admin only). On success: 204 No Content. Unknown id: 404.
- **FR-002**: In one transaction, delete in order: `response` → `task` → `item` → `block` → `import_batch` for that `batch_id` (and only that batch).
- **FR-003**: Do **not** delete `participant`, consent, access sessions, or other batches.
- **FR-004**: Batch HAL resource advertises DELETE affordance; collection list remains GET.
- **FR-005**: Import UI: delete control per previous import + confirmation; toast on success/failure; i18n.
- **FR-006**: App version **0.57.0**; 1.0 gated; no cloud; clean local staging on 8080.

## Success Criteria

- **SC-001**: API test: confirm batch, add responses, DELETE, assert batch/items/tasks/responses gone; other batch intact.
- **SC-002**: ROADMAP 057 Complete; staging wiped and rebuilt for manual test.

## Assumptions

- Queue position gaps after a mid-list delete are acceptable (chooser still orders by `queue_position`).
- `system_eval_order` may temporarily name a removed system; next view merges to known systems only (051).
- Destructive action requires an explicit confirm in the UI (not a single click).
