# Feature Specification: Valid change-impact × maintenance-operation pairs

**Feature Branch**: `045-impact-operation-pair`

**Created**: 2026-11-30

**Status**: Complete

**Input**: Each item stores `changeImpact` × `maintenanceOperation`. The axes are distinct, but not every pair is valid on the same test case. The API and UI MUST reject the four forbidden pairs and only accept the twelve allowed ones. Version **0.45.0**.

**Depends on**: 008, 012, 038, 044

## Allowed pairs (12)

| Impact | Operations |
|---|---|
| LOW | KEEP, UPDATE, MERGE, SPLIT, REASSIGN |
| HIGH | UPDATE, REMOVE, CREATE, MERGE, SPLIT, REASSIGN, FLAG |

Didactic reference (do not rewrite production CSVs): `ISSTA_2027/src/inputs/oracle/minitest-minioracle.csv` (12 rows, one per allowed pair). Leave `t1_minitest_*` and `veredito_minitest_vazio` untouched.

## Forbidden pairs (reject on draft/save, UI and API)

| Pair | Reason |
|---|---|
| HIGH + KEEP | Behavior changed ? cannot only Retain |
| LOW + REMOVE | Behavior intact ? cannot Discard alone |
| LOW + CREATE | No new behavior ? cannot Create alone |
| LOW + FLAG | FLAG = maintenance uncertainty; does not fit a decided LOW impact |

## User Scenarios

### US1 - API rejects forbidden pairs (P1)

1. Given a reserved item, When PUT draft uses a forbidden pair, Then `400 invalid-request` with code `invalid-impact-operation-pair` on both `changeImpact` and `maintenanceOperation`.
2. Given each of the twelve allowed pairs, When PUT draft, Then `200` and the draft is stored.
3. Given an unknown impact or operation code, When PUT, Then the existing isolated codes still win (`invalid-change-impact` / `invalid-maintenance-operation`) before the pair check.

### US2 - Item screen disables incompatible options (P1)

1. Given impact LOW, When the operation panel is shown, Then REMOVE, CREATE and FLAG radios are disabled and each shows a short reason why it cannot be chosen with low impact.
2. Given impact HIGH, When shown, Then KEEP is disabled with a short reason.
3. Given an operation already chosen that becomes incompatible after changing impact, When impact changes, Then the operation selection is cleared and Continue stays disabled until a valid pair is chosen.
4. Given an operation chosen first, When an incompatible impact would be selected, Then that impact radio is disabled with a reason (vice-versa).
5. Given pt-BR / es-ES, When disabled reasons are shown, Then they are translated (`i18n:check`).

## Requirements

- **FR-001**: `ResponseCodes.firstError` checks isolated codes first, then forbidden pairs ? `invalid-impact-operation-pair`.
- **FR-002**: `DraftService` maps that code onto both `changeImpact` and `maintenanceOperation` field errors.
- **FR-003**: Frontend shares the same allow-list; disables incompatible radios with reasons; blocks submit of forbidden pairs.
- **FR-004**: `QueueRulesTest` and `TaskDraftTest` cover the four invalid pairs and at least one valid pair per impact axis.
- **FR-005**: App version **0.45.0**; 1.0 gated; no cloud; clean local staging. Do not alter production minitest CSVs of the scripts.

## Success Criteria

- **SC-001**: Manual staging: pick LOW and see REMOVE/CREATE/FLAG disabled with reasons; pick HIGH and see KEEP disabled; API rejects a forced forbidden pair.
- **SC-002**: Unit/API tests green; ROADMAP 045 Complete.
