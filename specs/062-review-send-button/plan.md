# Implementation Plan: Review send button under the confirmation message

**Branch**: `cursor/confirmation-save-float-45a3` | **Date**: 2026-12-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/062-review-send-button/spec.md`

## Summary

On `/label/review`, place one highlighted green send button immediately below the intro message. The label states that entered answers only count to finish 1 task of X classifications if the rater confirms the send by clicking that button. X is `task.size`. Submit, drafts, cancel and other evaluation rules stay as they are. Version **1.2.0**. Clean local staging only.

## Technical Context

**Language/Version**: Java 25 LTS; TypeScript / Angular 22.2.x

**Primary Dependencies**: Angular Material 22.2.x; existing `vd:submit`

**Storage**: MySQL 9.7; no schema change

**Testing**: Vitest review tests; e2e `queue.spec.ts` button name; `i18n:check`

**Target Platform**: Local Docker staging (`compose.yaml` profile `staging`)

**Project Type**: Web app (Angular + Spring Boot, one container)

**Performance Goals**: Submit still under 2 seconds in normal use

**Constraints**: Constitution 2.7.1; no production deploy; no TCLE change; no production database

**Scale/Scope**: Review screen of the labeling flow

## Constitution Check

| Principle | Status |
|---|---|
| I. Stack | Pass — Angular Material filled button; existing API; three locales |
| II. Tests | Pass — review tests for placement, green class, label with X, disabled states |
| III. Integrity | Pass — Submit still finalizes the block in the existing transaction |
| IV. Privacy | Pass — local staging only; fictitious Minitest participants |
| V. Simplicity | Pass — UI copy and placement only |

Post-design: still pass. No schema migration.

## Technical approach

| Area | Change |
|---|---|
| Review template | Move the send button to sit immediately after `label.review.intro`. Keep incomplete hint and first-pending link after the list. |
| Style | Class `submit` kept for tests. Add `send-confirm`: green fill, wrapping label, full width up to a readable max. |
| Copy | New `label.review.submit` source with interpolation of task size. pt-BR and es-ES targets. |
| Tests | Button is the next sibling after the intro; label contains size `2`; incomplete stays disabled. |
| Version | `1.2.0` / `1.2.0+dev` |

## Project Structure

```text
frontend/src/app/label/review/review.component.{ts,spec.ts}
frontend/src/locale/messages.pt-BR.xlf
frontend/src/locale/messages.es-ES.xlf
frontend/e2e/queue.spec.ts
```

## Out of scope

- Auto-submit on confirmation
- Changing queue, pairs, cancel, TCLE, production, or Cloud SQL
- Changing the review intro message itself

## Artifacts

- [research.md](./research.md)
- [data-model.md](./data-model.md)
- [contracts/web.md](./contracts/web.md)
- [quickstart.md](./quickstart.md)
