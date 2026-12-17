# Feature Specification: Reorder systems for evaluation (contingency)

**Feature Branch**: `051-system-eval-order`

**Created**: 2026-12-17

**Status**: Complete

**Input**: The administrator MUST be able to **reorder the systems** that enter labeling, so that if few participants join, smaller projects can be prioritized first. The next-task queue MUST prefer free/expired tasks of systems earlier in that order, while keeping the existing 10-item blocks and Av1/Av2 pairing rules. Version **0.51.0**.

**Depends on**: 005, 007, 042

## Queue rules confirmation (read-only inventory)

| Rule the researcher asked about | Status in Veredito today |
|---|---|
| Same person may take only **~10 items per system** | **Confirmed.** Spec **042**: at most **one block** per `system` per rater (`reserved` or `completed`). Default `block_size` is **10** (last block may be smaller). Cancel frees the system; complete keeps it held. |
| Different people alternate **Av1 / Av2** to form pairs quickly | **Confirmed.** On import, each block inserts **role 1 then role 2** as consecutive `queue_position` values. `NextTaskChooser` takes the first free/expired task in order, and never gives the other role of a **held** block to the same person. So the next distinct volunteer typically receives the sibling role of the same block before later blocks. |

This feature does **not** change those two rules; it only adds a **system priority** sort key in front of `queue_position`.

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Import → tasks | Contiguous `queue_position` in CSV/batch order; R1 then R2 per block | No admin control of which **system** is offered first |
| Next-task chooser | `ORDER BY queue_position` only (+ 042 filters) | Cannot prioritize smaller systems mid-study |
| Admin UI | Dashboard / import / export | No system-order screen |

## User Scenarios

### US1 - Administrator reorders systems (P1)

1. Given imported items for systems A, B, C, When the administrator opens System evaluation order, Then they see every distinct system (with those already ordered first, then any new systems).
2. Given they move B before A and save, When the order is stored, Then GET returns `[B, A, C, …]`.
3. Given an empty study (no items), When they open the screen, Then it shows an empty state (no order to edit).

### US2 - Queue prefers earlier systems (P1)

1. Given order `[small, large]` and free tasks for both, When a new eligible participant reserves, Then they receive a free/expired task of `small` before any of `large` (among tasks they are allowed to take under 007/042).
2. Given order is empty/null, When they reserve, Then behaviour matches today (pure `queue_position`).
3. Given two roles of the same block, When two different people reserve in sequence, Then they still tend to form the Av1/Av2 pair (role 1 then role 2 remain consecutive within that system’s tasks).

## Requirements

- **FR-001**: Persist an ordered list of system names on `config` (JSON array). Missing systems in the list are appended after, by first-seen / natural order among themselves.
- **FR-002**: Admin GET/PUT HAL resource `vd:system-order`; PUT replaces the full ordered list (must be a permutation of currently known systems, or a prefix plus omitted unknowns treated as append — validate: every name exists in `item.system`, no duplicates).
- **FR-003**: `NextTaskChooser` ranks candidates by system priority (minimum rank among the block’s systems), then `queue_position`; 042 held-block / held-system filters unchanged.
- **FR-004**: Admin UI with up/down (or equivalent) reorder + save; link from dashboard and account menu; i18n.
- **FR-005**: Document the queue confirmation table above in this spec (done).
- **FR-006**: App version **0.51.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Unit test: with order `[itrust, minitest]`, chooser picks itrust free task before minitest even if minitest has a lower `queue_position`.
- **SC-002**: API/UI round-trip of system order; staging clean for manual test.
- **SC-003**: ROADMAP 051 Complete at 0.51.0.

## Assumptions

- A block is normally one system; if a block ever had multiple systems, the earliest priority among them wins.
- Reordering does not rewrite stored `queue_position` values (presentation/selection order only).
