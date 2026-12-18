# Plan: 058-study-open-gate

**Branch**: `cursor/study-open-gate-a4fd` | **Date**: 2026-12-18 | **Spec**: [spec.md](./spec.md)

## Summary

Admin `study_open` flag (default false) gates TCLE and labeling after profile; dashboard slide toggle. Version **0.58.0**.

## Technical approach

| Area | Change |
|---|---|
| DB | Flyway `V17__study_open.sql`: `config.study_open` default false |
| Domain | `OnboardingRules.stepOf(..., studyOpen)`: profile before not-open; not-open if `!studyOpen` or no form |
| Persistence / API | `ConfigRepository` + `StudyOpenService` + `GET/PUT …/study-open`; entry `vd:study-open` |
| Onboarding wiring | `OnboardingService` reads `studyOpen` when computing step / eligibility |
| Admin UI | Dashboard page-panel + `mat-slide-toggle`; i18n |
| Tests | Rules unit tests; API round-trip; onboarding step when closed |
| Version | `0.58.0` (staging wipe with 059) |

## Out of scope

- Changing consent form publish rules; cloud / 1.0; rewriting block sizes (059).
