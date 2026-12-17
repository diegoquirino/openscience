# Feature Specification: Label preview as its own admin screen

**Feature Branch**: `cursor/admin-labels-preview-a4fd` (Spec Kit **056**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: The per-system Av1/Av2 classification **preview leaves the dashboard**. It becomes a **dedicated admin screen**, reached by an **action card** and a **menu item**. The table MUST show impact and operation codes as the same **light-background / dark-text colored tags** as the item screen (055). Version **0.56.0**.

**Depends on**: 009, 010, 017, 053, 055

## Mapping (inventory)

| Surface | Today (053) | Gap |
|---|---|---|
| Dashboard | Inline expandable label preview panel | Too heavy on the progress home |
| Menu / cards | No dedicated entry | Need card + menu shortcut |
| Preview cells | Plain `LOW · KEEP` text | Should reuse 055 color tags |

## User Scenarios

### US1 - Dedicated preview screen (P1)

1. Given the administrator, When they open Label preview from the dashboard card or account menu, Then `/admin/label-preview` shows per-system expandable tables with the same lean columns as 053.
2. Given the dashboard, When opened, Then the inline label-preview panel is **gone**; only the access card remains among the action cards.
3. Given no items, When the preview screen opens, Then it shows an empty state (no fake rows).

### US2 - Colored tags in the table (P1)

1. Given a completed Av1/Av2 pair, When a row is shown, Then impact and operation appear as separate colored tags (light bg, dark text), not a single unstyled string.
2. Given a missing side, When shown, Then that cell shows an em dash without inventing tags.

## Requirements

- **FR-001**: Move `labelPreview` off the dashboard snapshot onto HAL `vd:label-preview` (`GET /api/v1/administrator/label-preview`); dashboard no longer returns `labelPreview`.
- **FR-002**: Admin UI `/admin/label-preview`; remove dashboard panel; add dashboard/hub action card + shell menu; i18n.
- **FR-003**: Table cells use 055 tag classes for impact and operation codes.
- **FR-004**: App version **0.56.0**; 1.0 gated; no cloud; **clean local staging** for manual test.

## Success Criteria

- **SC-001**: Dashboard JSON has no `labelPreview`; dedicated endpoint returns the preview.
- **SC-002**: UI has card/menu; tags render; staging wiped and rebuilt on 8080.
- **SC-003**: ROADMAP 054–056 Complete; product at 0.56.0.

## Assumptions

- Preview column set stays the lean 053 set (editKey, uc, kind, field, raters, agree).
- No PII (same as 010/053).
