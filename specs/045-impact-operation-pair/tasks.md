# Tasks: 045-impact-operation-pair

**Input**: Design documents from `/specs/045-impact-operation-pair/`

**Prerequisites**: [044-sync-scroll-after-note](../044-sync-scroll-after-note/tasks.md) Complete. Execute **strictly in task order**.

## Phase 1: Setup

- [x] T001 Bump app to `0.45.0`
- [x] T002 Point `.specify/feature.json`; add 045 to ROADMAP
- [x] T003 Spec/plan/tasks for 045

## Phase 2: Backend

- [x] T004 `ResponseCodes.firstError` pair check + `QueueRulesTest` (4 invalid + 1 valid per axis)
- [x] T005 `DraftService` maps pair code to both fields; `TaskDraftTest` API coverage

## Phase 3: Frontend

- [x] T006 Shared allow-list helper; disable incompatible radios with reasons; clear invalid selection; block submit; Vitest; i18n

## Phase 4: Polish

- [x] T007 Clean local staging; Complete; push; no cloud; no 1.0
