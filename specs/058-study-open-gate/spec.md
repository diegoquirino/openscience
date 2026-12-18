# Feature Specification: Study-open gate (admin toggle)

**Feature Branch**: `cursor/study-open-gate-a4fd` (Spec Kit **058**)

**Created**: 2026-12-18

**Status**: Complete

**Input**: The administrator MUST be able to open or close the study with a dashboard toggle. While closed, participants MAY complete the profile (and keep signed-in data access), but MUST NOT reach the consent form (TCLE) or labeling. The “study not open yet” closing screen covers both a closed study and a missing current consent form. Version **0.58.0**.

**Depends on**: 006, 013, 017, 050

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| `OnboardingRules` | `NOT_OPEN` when no current consent form, **before** profile | Profile is blocked when there is no form; no admin “study open” flag |
| Closing `/not-open` | Used for missing form | Must also apply when `study_open = false` after profile |
| Dashboard | Action cards only | No study-open control (contrast: official TCLE toggle on e-mail settings) |
| `config` | No `study_open` column | Need boolean, default **false** |

## User Scenarios

### US1 - Administrator opens or closes the study (P1)

1. Given a clean install, When the administrator opens the dashboard, Then Study open is off (`studyOpen: false`).
2. Given they turn the toggle on and it saves, When GET study-open is called, Then it returns `studyOpen: true`.
3. Given they turn it off again, When a profiled participant asks for onboarding, Then the step is `not-open` (even if a current consent form exists).

### US2 - Profile allowed while closed; TCLE and labeling gated (P1)

1. Given `study_open = false` and a current consent form, When a new participant signs in without a profile, Then the pending step is `profile` (not `not-open`).
2. Given that participant completes the profile, When onboarding is read again, Then the step is `not-open` and they see the closing screen; they MUST NOT receive `vd:consent-form` / consent decision / next-task affordances as if eligible.
3. Given `study_open = true` and a current form, When the same participant continues, Then the step is `consent` (then screening / participation as today).
4. Given `study_open = true` but no current form, When a profiled participant continues, Then the step remains `not-open`.

### US3 - Ineligible still wins (P2)

1. Given a participant who answered screening “no”, When `study_open` is false or the form is missing, Then the step is still `ineligible`.

## Requirements

- **FR-001**: Flyway adds `config.study_open BOOLEAN NOT NULL DEFAULT FALSE`.
- **FR-002**: Admin HAL resource `vd:study-open` at `GET/PUT /api/v1/administrator/study-open` with body `{ "studyOpen": boolean }`.
- **FR-003**: `OnboardingRules` order: `ineligible` → `profile` (if incomplete) → `not-open` when `!studyOpen` **or** no current form → `consent` → `screening` → `participation`.
- **FR-004**: Dashboard: page-panel under the action grid with a Material slide toggle for Study open; save on toggle (or explicit save); i18n pt-BR / en-US / es-ES.
- **FR-005**: Update problem/closing copy only as needed so “not open” remains accurate for both causes; do not expose admin internals to participants.
- **FR-006**: App version **0.58.0**; 1.0 gated; no cloud; clean staging deferred until 059.

## Success Criteria

- **SC-001**: Unit + API tests cover open/closed and profile-before-gate.
- **SC-002**: ROADMAP 058 Complete at 0.58.0 (staging wipe with 059).

## Assumptions

- Default closed protects a clean install until the researcher opens the study.
- When `study_open` becomes false, anyone who already finished the profile (including former eligible raters) gets step `not-open`, so labeling stops until the study is opened again. Ineligible remains ineligible.
