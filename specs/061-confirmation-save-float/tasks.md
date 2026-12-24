# Tasks: 061-confirmation-save-float

**Input**: Design documents from `/specs/061-confirmation-save-float/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

## Phase 1: Setup

- [x] T001 Point `.specify/feature.json` at `specs/061-confirmation-save-float` and add ROADMAP row 061

## Phase 2: Foundational

- [x] T002 Add `peekUnsaved` to `frontend/src/app/core/language.service.ts` (read without consuming)
- [x] T003 Add persist-complete-drafts helper on `frontend/src/app/label/label.service.ts` using existing `vd:save-response`

## Phase 3: User Story 1 - Persist on confirmation (P1)

**Goal**: Reaching confirmation stores complete answers as drafts; Submit still finalizes.

**Independent Test**: Reload confirmation before Submit and still see the same answers.

- [x] T004 [US1] Save a complete item answer on leave in `frontend/src/app/label/item/item.component.ts` and `frontend/src/app/app.routes.ts`
- [x] T005 [US1] On review load, persist complete unsaved answers then show server drafts in `frontend/src/app/label/review/review.component.ts`
- [x] T006 [US1] Tests in `frontend/src/app/label/item/item.component.spec.ts` and `frontend/src/app/label/review/review.component.spec.ts`

## Phase 4: User Story 2 - Floating actions (P1)

**Goal**: Item action buttons stay at the bottom while scrolling.

**Independent Test**: Open an item, scroll, buttons remain visible at the bottom.

- [x] T007 [US2] Move Back / Continue / Cancel to a sticky bottom bar in `frontend/src/app/label/item/item.component.html` and `item.component.scss`
- [x] T008 [US2] Keep `data-testid="panel-actions"` and update panel-count assertion in `item.component.spec.ts`

## Phase 5: User Story 3 - Other rules unchanged (P1)

- [x] T009 [US3] Keep Continue, Submit, Cancel, pairs and reservation behaviour; existing item/review tests still pass

## Phase 6: Polish

- [x] T010 Bump version to **1.1.0** / `1.1.0+dev` (pom, package.json/lock, compose, Dockerfile, SystemVersion, write-build-info)
- [x] T011 Run frontend tests; clean local staging; mark ROADMAP 061 Complete

## Dependencies

- T002–T003 before US1
- US2 can proceed with US1 (same item files: do US1 then US2)
- T010–T011 last

## Implementation strategy

MVP is US1 + US2 together: confirmation persist and floating item actions. No production deploy.
