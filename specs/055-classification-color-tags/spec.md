# Feature Specification: Classification color tags (impact and operations)

**Feature Branch**: `cursor/admin-labels-preview-a4fd` (Spec Kit **055**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: On the **classification (item) screen**, change-impact codes **LOW** and **HIGH** MUST appear as **colored tags** with **light backgrounds** and **dark text**, and with a **larger** label font. Maintenance operations MUST use the same tag pattern with distinct **identity** pastel tones (also light bg + dark text). Version **0.55.0**.

**Depends on**: 008, 012, 037, 038, 045

## Display choices

| Element | Presentation |
|---|---|
| Impact LOW / HIGH | Pill/tag around the radio option label; light green / light red; **dark** lettering; **larger** than body |
| Operations KEEP…FLAG | Same tag shape; distinct light identity colors; dark lettering; normal tag size (not as large as impact) |
| Contrast | Backgrounds stay **light** so text stays **dark** (never light-on-dark for these codes) |

## User Scenarios

### US1 - Impact tags on the item screen (P1)

1. Given the change-impact panel, When options are shown, Then each option label is wrapped in a tag (LOW light green, HIGH light red) with dark text and larger font.
2. Given an option is disabled by pair rules, When shown, Then the tag remains recognizable (opacity may drop) without switching to light-on-dark.

### US2 - Operation identity tags (P1)

1. Given the maintenance-operation panel, When options are shown, Then each operation label is a colored tag with a distinct light pastel and dark text.
2. Given the same codes appear elsewhere later (e.g. label preview), When reused, Then they share the same CSS classes / tokens.

## Requirements

- **FR-001**: Shared CSS tokens/classes for impact and operation code tags (light bg, dark text).
- **FR-002**: Item screen wraps impact and operation option labels in those tags; impact tags use a larger font.
- **FR-003**: Colors are identity-stable across locales (codes drive class names, not translated strings).
- **FR-004**: App version **0.55.0**; 1.0 gated; no cloud; staging after 056.

## Success Criteria

- **SC-001**: Item UI tests assert tag classes on LOW/HIGH and at least one operation.
- **SC-002**: ROADMAP 055 Complete at 0.55.0 (staging after 056).

## Assumptions

- Explanations under each radio stay plain body text (not inside the tag).
- Exact hex values may be chosen by the implementer as long as they stay light pastels with dark text.
