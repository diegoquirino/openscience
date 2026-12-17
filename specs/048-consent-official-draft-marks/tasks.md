# Tasks: 048-consent-official-draft-marks

**Input**: Design documents from `/specs/048-consent-official-draft-marks/`

**Prerequisites**: [047-ethics-consent-settings](../047-ethics-consent-settings/tasks.md) Complete. Execute **strictly in task order**.

## Phase 1: Setup

- [ ] T001 Bump app to `0.48.0`
- [ ] T002 Point `.specify/feature.json`; add 048 to ROADMAP
- [ ] T003 Spec/plan/tasks for 048

## Phase 2: Backend

- [ ] T004 `ConsentDraftMarkStripper` + unit tests
- [ ] T005 Wire into `ConsentService`; API test official on/off

## Phase 3: Frontend / polish

- [ ] T006 Admin official-flag hint + i18n
- [ ] T007 Clean local staging; Complete; push; no cloud; no 1.0
