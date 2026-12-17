# Tasks: 047-ethics-consent-settings

**Input**: Design documents from `/specs/047-ethics-consent-settings/`

**Prerequisites**: [046-suite-collapsed-subtitle](../046-suite-collapsed-subtitle/tasks.md) Complete. Execute **strictly in task order**.

## Phase 1: Setup

- [X] T001 Bump app to `0.47.0`
- [X] T002 Point `.specify/feature.json`; add 047 to ROADMAP
- [X] T003 Spec/plan/tasks for 047 (mapping included)

## Phase 2: Backend

- [X] T004 Flyway V15: ethics columns + consent_official + template placeholder rewrite
- [X] T005 Invite settings + renderer + consent `provisional` on API
- [X] T006 API / renderer tests

## Phase 3: Frontend

- [X] T007 Admin e-mail settings UI (ethics + official flag; restore CAAE/URL); i18n
- [X] T008 Consent provisional notice; component tests

## Phase 4: Polish

- [X] T009 Clean local staging (DB + app); Complete; push; no cloud; no 1.0
