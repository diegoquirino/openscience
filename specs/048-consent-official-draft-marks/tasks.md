# Tasks: 048-consent-official-draft-marks

**Input**: Design documents from `/specs/048-consent-official-draft-marks/`

**Prerequisites**: [047-ethics-consent-settings](../047-ethics-consent-settings/tasks.md) Complete. Execute **strictly in task order**.

## Phase 1: Setup

- [X] T001 Bump app to `0.48.0`
- [X] T002 Point `.specify/feature.json`; add 048 to ROADMAP
- [X] T003 Spec/plan/tasks for 048

## Phase 2: Backend

- [X] T004 `ConsentDraftMarkStripper` + unit tests
- [X] T005 Wire into `ConsentService`; API test official on/off

## Phase 3: Frontend / polish

- [X] T006 Admin official-flag hint + i18n
- [X] T007 Clean local staging; Complete; push; no cloud; no 1.0
