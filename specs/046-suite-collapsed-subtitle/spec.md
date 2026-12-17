# Feature Specification: Test suite collapsed by default with regenerate-all subtitle

**Feature Branch**: `046-suite-collapsed-subtitle`

**Created**: 2026-12-17

**Status**: Complete

**Input**: On the item labeling screen (where the rater chooses change impact and maintenance operation), the **Test suite** panel MUST start **collapsed**. A short subtitle (or citation) under the panel title MUST state that the suite view is a simulation of the regenerate-all approach (rebuild everything from scratch). Version **0.46.0**.

**Depends on**: 022, 040, 044

## User Scenarios

### US1 - Test suite starts collapsed (P1)

1. Given the rater opens an item, When the item screen loads, Then the **Test suite** expansion panel is collapsed.
2. Given that panel is collapsed, When the rater expands it, Then the Before/After suite content (spec 040/041) is available as before.
3. Given the other panels (Change, Change impact, Maintenance operation, Comment, Actions), When the item screen loads, Then they remain expanded by default (unchanged from 022/040).

### US2 - Regenerate-all subtitle on the Test suite header (P1)

1. Given the Test suite panel (collapsed or expanded), When the header is visible, Then a subtitle under the title states that this is a simulation of the regenerate-all approach (rebuild everything from scratch).
2. Given pt-BR / es-ES, When the subtitle is shown, Then it is translated (`i18n:check`).

## Requirements

- **FR-001**: `panel-tests` MUST NOT be expanded by default; rater can expand it.
- **FR-002**: Subtitle under the Test suite title (Material panel description or equivalent citation), sober wording; English source in the repository; pt-BR / es-ES targets. Meaning aligned with: simulation of regenerate-all (rebuild everything from scratch).
- **FR-003**: The longer Maintenance operation After note from spec 044 stays; this subtitle is the short cue on the suite panel itself.
- **FR-004**: App version **0.46.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Manual staging: on an item, Test suite is collapsed; subtitle visible; expand shows suite content.
- **SC-002**: Unit test asserts collapsed default + subtitle text; ROADMAP 046 Complete at 0.46.0.

## Assumptions

- Subtitle is always shown (not only when After differs); it frames the panel for every item.
- No API, CSV or import changes.
