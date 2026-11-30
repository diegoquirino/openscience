# Feature Specification: Toast severity colours and field error state

**Feature Branch**: `043-toast-severity-field-errors`

**Created**: 2026-11-30

**Status**: Complete

**Input**: Toast balloons look the same colour for every kind. They MUST be visually distinct for at least **info**, **warn**, and **error** (and keep **success** distinct). When an API rejects a value that belongs to a form control (e.g. wrong access code), the control MUST enter Material error state (red outline + `mat-error`) **in addition to** the toast. Version **0.43.0**.

**Depends on**: 019, 004

## User Scenarios

### US1 - Distinguish toast kinds by colour (P1)

1. Given `toast.error` / `warn` / `info` / `success`, When the snack bar opens, Then its surface colour and text colour clearly differ by kind (error ? system error red; warn amber; info secondary/neutral; success green).
2. Given the shared Close (or action) button, When shown, Then its colour remains readable on that surface.

### US2 - Wrong access code marks the field (P1)

1. Given the access-code step, When the API returns `invalid-code`, Then a toast error appears **and** the code field is invalid (red outline) with an inline `mat-error` (wrong-code / attempts text).
2. Given `code-expired`, When shown, Then toast error **and** the code field is in error state; “Send a new code” remains available as today.
3. Given client-side shape validation (too few digits), When submit is attempted, Then only `mat-error` for the shape (no toast), as today.

## Requirements

- **FR-001**: Global toast CSS MUST apply kind colours with enough specificity that Material 3 snack-bar surfaces actually show them (not only unused CSS variables).
- **FR-002**: Access-code `invalid-code` and `code-expired` MUST `setErrors` + `markAsTouched` on the code control and keep the toast.
- **FR-003**: Inline field messages for server-side code failures MUST be localised; toast may repeat or complement the same meaning.
- **FR-004**: App version **0.43.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Manual staging: error/warn/info/success toasts look different; wrong code shows red field + toast.
- **SC-002**: Unit tests for toast `panelClass` and code field error on `invalid-code`; ROADMAP 043 Complete.
