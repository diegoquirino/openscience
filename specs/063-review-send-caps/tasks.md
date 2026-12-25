# Tasks: 063-review-send-caps

**Input**: Design documents from `/specs/063-review-send-caps/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

## Phase 1: Setup

- [x] T001 Point `.specify/feature.json` at `specs/063-review-send-caps` and add ROADMAP row 063

## Phase 2: User Story 1 - All-caps label (P1)

**Goal**: Review send button shows the new capitals wording in three languages.

**Independent Test**: Open review in pt-BR and read the button.

- [x] T002 [US1] Replace the send label in `frontend/src/app/label/review/review.component.ts`
- [x] T003 [US1] Update pt-BR and es-ES in `frontend/src/locale/messages.pt-BR.xlf` and `messages.es-ES.xlf`

## Phase 3: User Story 2 - Other rules unchanged (P1)

- [x] T004 [US2] Update `review.component.spec.ts` and `frontend/e2e/queue.spec.ts`; keep Submit and disabled states

## Phase 4: Polish

- [x] T005 Bump version to **1.2.1** / `1.2.1+dev`
- [x] T006 Run review tests and i18n:check; clean local staging; mark spec and ROADMAP 063 Complete

## Dependencies

- T001 before implementation
- T002–T004 together
- T005–T006 last
