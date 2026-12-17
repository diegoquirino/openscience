# Feature Specification: Admin-configurable items per rater (block size)

**Feature Branch**: `cursor/admin-labels-preview-a4fd` (Spec Kit **054**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: The administrator MUST be able to configure the **maximum number of items evaluated per rater per system block** (`block_size`), choosing among **5, 10, 15, 20, 25, 30**. Version **0.54.0**.

**Depends on**: 005, 007, 042, 051

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| `config.block_size` | Default **10**; used at import to size blocks | No admin UI; value only via DB/seed |
| Import preview / confirm | Reads `config.blockSize()` | Cannot change before import without DB edit |
| Spec 042 | At most one block per system per rater | Block length still fixed at import |

## User Scenarios

### US1 - Administrator sets items per rater (P1)

1. Given the administrator opens **Items per rater**, When the screen loads, Then they see the current `block_size` and the allowed options 5, 10, 15, 20, 25, 30.
2. Given they choose 15 and save, When GET is called again, Then it returns `blockSize: 15`.
3. Given they PUT a value outside that set (e.g. 12), When validated, Then the API rejects with 400 and the stored value is unchanged.

### US2 - Future imports use the new size (P1)

1. Given `block_size` is 20 and no batch is imported yet, When the administrator previews/confirms an import, Then planned block sizes are chunks of 20 (last block may be smaller).
2. Given blocks already exist from a previous import, When `block_size` changes, Then existing blocks and tasks are **not** rewritten; only later imports use the new size.

## Requirements

- **FR-001**: Persist `config.block_size`; admin GET/PUT HAL resource `vd:block-size` with body `{ "blockSize": N }` where N ∈ {5,10,15,20,25,30}.
- **FR-002**: Admin UI (`/admin/block-size`) with radio/select of those six options + save; link from dashboard action cards and account menu; i18n.
- **FR-003**: Import preview/confirm continues to call `config.blockSize()` (no change to `BlockPlan` algorithm beyond the configured N).
- **FR-004**: App version **0.54.0**; 1.0 gated; no cloud; clean local staging deferred until 056.

## Success Criteria

- **SC-001**: API round-trip of allowed sizes; illegal sizes rejected.
- **SC-002**: ROADMAP 054 Complete at 0.54.0 (staging after 056).

## Assumptions

- Changing size mid-study does not resize existing blocks (researcher re-imports if a new size is required for new systems).
