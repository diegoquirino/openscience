# Tasks: 062-review-send-button

**Input**: Design documents from `/specs/062-review-send-button/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

## Phase 1: Setup

- [x] T001 Point `.specify/feature.json` at `specs/062-review-send-button` and add ROADMAP row 062

## Phase 2: User Story 1 - Send button under the intro (P1)

**Goal**: Highlighted green send button immediately below the review message.

**Independent Test**: Open review; the green button is the next control after the intro.

- [x] T002 [US1] Move Submit immediately below the intro in `frontend/src/app/label/review/review.component.ts`
- [x] T003 [US1] Style `.submit.send-confirm` green with a wrapping label in the same file

## Phase 3: User Story 2 - Confirmation wording with X (P1)

**Goal**: Label states that answers only count after clicking, with X = task size, in three languages.

**Independent Test**: Review of a task of size X shows X in the label.

- [x] T004 [US2] Interpolate task size in the send label and keep `label.review.submit`
- [x] T005 [US2] Add pt-BR and es-ES targets in `frontend/src/locale/messages.pt-BR.xlf` and `messages.es-ES.xlf`

## Phase 4: User Story 3 - Other rules unchanged (P1)

- [x] T006 [US3] Keep Submit, incomplete, expired and confirmation-persist behaviour; update `review.component.spec.ts` and `frontend/e2e/queue.spec.ts`

## Phase 5: Polish

- [x] T007 Bump version to **1.2.0** / `1.2.0+dev` (pom, package.json/lock, compose, Dockerfile, SystemVersion, write-build-info)
- [x] T008 Run frontend tests and i18n:check; clean local staging; mark spec and ROADMAP 062 Complete

## Dependencies

- T001 before implementation files
- T002–T003 before T004
- T006 with T002–T005
- T007–T008 last

## Implementation strategy

MVP is US1 + US2: one green send button under the intro, with the confirmation label. No production deploy.
