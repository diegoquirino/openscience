# Plan: 043-toast-severity-field-errors

**Branch**: `043-toast-severity-field-errors` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

## Summary

Make toast kinds visually distinct under Material 3; mark the access-code field on server rejection. Version **0.43.0**.

## Technical approach

| Area | Change |
|---|---|
| Styles | Rewrite toast rules in `styles.scss`: compound selectors `.toast.toast-*` + explicit `background-color` / `color` on `.mdc-snackbar__surface`. |
| Code step | On `invalid-code` / `code-expired`, set control errors + inline message; keep toast. |
| i18n | Field message for wrong/expired code if new unit; `i18n:check`. |
| Version | `0.43.0` / `0.43.0+dev`. |

## Out of scope

- Redesign of all forms; replacing MatSnackBar; cloud / 1.0.
