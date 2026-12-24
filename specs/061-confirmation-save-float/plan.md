# Implementation Plan: Save on confirmation and floating evaluation actions

**Branch**: `cursor/confirmation-save-float-45a3` | **Date**: 2026-12-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/061-confirmation-save-float/spec.md`

## Summary

When the rater reaches `/label/review`, persist every complete answer of the held block as a draft (including an item edited from confirmation). Keep Submit as the later action that makes labels final. Float Back / Continue / Cancel at the bottom of each item screen. Version **1.1.0**. Clean local staging only.

## Technical Context

**Language/Version**: Java 25 LTS; TypeScript / Angular 22.2.x

**Primary Dependencies**: Angular Material 22.2.x; Spring Boot 4.1.2; existing HAL draft `PUT` (`vd:save-response`)

**Storage**: MySQL 9.7; no schema change; drafts stay in `response`

**Testing**: Vitest (item, review, language); existing REST Assured suite unchanged unless a regression appears

**Target Platform**: Local Docker staging (`compose.yaml` profile `staging`)

**Project Type**: Web app (Angular + Spring Boot, one container)

**Performance Goals**: Each save still under 2 seconds in normal use

**Constraints**: Constitution 2.7.1; no production deploy; no TCLE change; no production database

**Scale/Scope**: Item screen + review screen of the labeling flow

## Constitution Check

| Principle | Status |
|---|---|
| I. Stack | Pass — Angular Material, existing API, no new service |
| II. Tests | Pass — front-end tests for persist-on-leave/review and floating actions |
| III. Integrity | Pass — drafts still saved in the existing transactional `PUT`; Submit still finalizes the block |
| IV. Privacy | Pass — local staging only; fictitious Minitest participants |
| V. Simplicity | Pass — UI and client persist; no extra deployable |

Post-design: still pass. No schema migration.

## Technical approach

| Area | Change |
|---|---|
| Item screen | Move Back / Continue / Cancel out of the accordion into a sticky bottom bar (`data-testid="panel-actions"` kept). `canDeactivate` saves a complete answer before leaving the item. |
| Review | Before listing drafts, persist any complete unsaved item answers kept for a language switch, then load drafts from the server. Submit unchanged. |
| Language storage | `peekUnsaved` reads without consuming; persist then `clearUnsaved`. |
| Tests | Item: floating bar present; persist on leave when the pair is complete. Review: persist unsaved complete answers on load. |
| Version | `1.1.0` / `1.1.0+dev` |

## Project Structure

```text
frontend/src/app/label/item/item.component.{ts,html,scss,spec.ts}
frontend/src/app/label/review/review.component.{ts,spec.ts}
frontend/src/app/label/label.service.ts
frontend/src/app/core/language.service.ts
frontend/src/app/app.routes.ts
```

## Out of scope

- Auto-submit of the block on confirmation
- Changing queue, pairs, cancel, TCLE, production, or Cloud SQL
- Floating admin screens

## Artifacts

- [research.md](./research.md)
- [data-model.md](./data-model.md)
- [contracts/web.md](./contracts/web.md)
- [quickstart.md](./quickstart.md)
