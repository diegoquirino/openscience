# Feature Specification: Synced Before/After scroll and After note on maintenance operation

**Feature Branch**: `044-sync-scroll-after-note`

**Created**: 2026-11-30

**Status**: Complete

**Input**: On the item screen, Before and After panes (Change and Test suite) MUST scroll together. On the Maintenance operation panel, a short note MUST explain that After is a partial regenerate-all-style view and that the chosen operation is the rater’s ideal maintenance scenario (a substitute for After). Version **0.44.0**.

**Depends on**: 008, 034, 040, 038

## User Scenarios

### US1 - Scroll Before and After together (P1)

1. Given two side-by-side panes with class `usecase` under the same columns group (Change or Test suite), When the rater scrolls one vertically or horizontally, Then the sibling pane scrolls to the same offsets.
2. Given only one column (edge layout), When shown, Then no sync is required and nothing breaks.

### US2 - Note under Maintenance operation (P1)

1. Given the Maintenance operation panel, When expanded, Then a note (role=note) states that After shows a partial result as if regenerate-all (rebuild everything from scratch) were applied, and that the chosen maintenance operation is the ideal scenario the participant sees—hence a substitute for After.
2. Given pt-BR / es-ES, When the note is shown, Then it is translated (`i18n:check`).

## Requirements

- **FR-001**: Sync scroll within each Before/After column pair on the item screen (not the single-side enlarge dialog).
- **FR-002**: Operation panel note as specified; sober wording; no hype.
- **FR-003**: App version **0.44.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Manual staging: scrolling one pane moves the other; note visible above or with the operation question.
- **SC-002**: Unit coverage for sync helper/directive and note presence; ROADMAP 044 Complete.
