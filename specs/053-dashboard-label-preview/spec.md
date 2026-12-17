# Feature Specification: Dashboard label preview per system

**Feature Branch**: `cursor/dashboard-rater-preview-a4fd` (Spec Kit **053**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: The progress dashboard MUST show, **per system**, a **line-by-line preview** of rater 1 and rater 2 classifications — a short row that previews what the export will carry, without a dense dump of full texts. Version **0.53.0**.

**Depends on**: 009, 010

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Dashboard | Queue counts, reservations, participants, languages, e-mail quota | No item-level Av1/Av2 labels |
| Export wide / rater | Full item + both raters (or one) | Too heavy to paste into the dashboard |

## Display choices (not dense)

| Include | Why |
|---|---|
| `edit_key`, `uc`, `kind`, `field` | Locates the row like the export key columns |
| Rater 1 / 2: `changeImpact` + `maintenanceOperation` | The classification itself |
| Optional agree flag (same pair / differ / incomplete) | Quick quality glance without reading two columns |
| Blank / em dash when a role has no final response | Shows incompleteness without inventing data |

| Omit | Why |
|---|---|
| origin / target / use case / suite bodies | Dense; already on the item screen |
| Comments | Long free text |
| Name / e-mail | Forbidden on dashboard (FR-005 of 010) |
| Full skill / consent / timestamps | Noise for a preview |

## User Scenarios

### US1 - Preview per system (P1)

1. Given imported items for one or more systems, When the administrator opens the dashboard, Then a **Label preview** section lists each system (expandable), with one summary row per item in export order.
2. Given both roles completed an item, When shown, Then the row shows Av1 and Av2 impact+operation codes and whether they agree.
3. Given only one role (or none) completed, When shown, Then missing side(s) appear empty and agree is not claimed.
4. Given no items, When the dashboard is empty, Then the preview section is absent or empty (no fake rows).

## Requirements

- **FR-001**: Snapshot includes `labelPreview`: systems in first-seen order; each with rows `{ editKey, uc, kind, field, rater1, rater2, agree }` where `raterN` is `{ changeImpact, maintenanceOperation }` or null; `agree` is true/false/null.
- **FR-002**: Same completion rule as export (task `completed` + response `final`); read-only; no PII.
- **FR-003**: Admin UI panel with per-system expansion; compact table; i18n.
- **FR-004**: App version **0.53.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: API/UI show per-system preview rows matching completed labels from the DB.
- **SC-002**: ROADMAP 053 Complete at 0.53.0; staging clean for manual test.

## Assumptions

- Preview mirrors the **classification** columns of the rater/wide exports, not the full CSV cell set.
- Systems with zero items do not appear.
