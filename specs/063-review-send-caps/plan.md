# Implementation Plan: All-caps review send button label

**Branch**: `cursor/confirmation-save-float-45a3` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/063-review-send-caps/spec.md`

## Summary

Replace the review send label with the all-caps click-here wording. Keep the green button under the intro and the existing Submit rule. Version **1.2.1**. Clean local staging only.

## Technical Context

**Language/Version**: Java 25 LTS; TypeScript / Angular 22.2.x

**Primary Dependencies**: Angular Material 22.2.x; existing `vd:submit`

**Storage**: MySQL 9.7; no schema change

**Testing**: Vitest review tests; e2e `queue.spec.ts`; `i18n:check`

**Target Platform**: Local Docker staging (`compose.yaml` profile `staging`)

**Project Type**: Web app (Angular + Spring Boot, one container)

**Performance Goals**: Submit still under 2 seconds in normal use

**Constraints**: Constitution 2.7.1; no production deploy; no TCLE change; no production database

**Scale/Scope**: Review send label only

## Constitution Check

| Principle | Status |
|---|---|
| I. Stack | Pass — same Material button; three locales |
| II. Tests | Pass — review test asserts the new label |
| III. Integrity | Pass — Submit still finalizes the block |
| IV. Privacy | Pass — local staging only |
| V. Simplicity | Pass — copy change only |

Post-design: still pass. No schema migration.

## Technical approach

| Area | Change |
|---|---|
| Review template | New `label.review.submit` source in capitals. Drop task-size interpolation. |
| Locales | pt-BR exact researcher wording; es-ES equivalent capitals. |
| Tests | Assert the English source label; e2e clicks the new pt-BR text. |
| Version | `1.2.1` / `1.2.1+dev` |

## Project Structure

```text
frontend/src/app/label/review/review.component.{ts,spec.ts}
frontend/src/locale/messages.pt-BR.xlf
frontend/src/locale/messages.es-ES.xlf
frontend/e2e/queue.spec.ts
```

## Out of scope

- Moving or recolouring the button
- Changing Submit, drafts, cancel, TCLE, production, or Cloud SQL

## Artifacts

- [research.md](./research.md)
- [data-model.md](./data-model.md)
- [contracts/web.md](./contracts/web.md)
- [quickstart.md](./quickstart.md)
