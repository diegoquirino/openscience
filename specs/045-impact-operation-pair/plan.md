# Plan: 045-impact-operation-pair

**Branch**: `045-impact-operation-pair` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

## Summary

Enforce the twelve allowed `changeImpact` × `maintenanceOperation` pairs end-to-end (domain, API, item UI). Version **0.45.0**.

## Technical approach

| Area | Change |
|---|---|
| Domain | `ResponseCodes`: allow-lists per impact; after code checks, refuse forbidden pairs with `invalid-impact-operation-pair`. |
| Draft API | `DraftService.fieldOf` ? both `changeImpact` and `maintenanceOperation` for the pair code (`LinkedHashMap`). |
| Frontend rules | Shared helper (mirror backend allow-lists); `canContinue` requires an allowed pair; clear the other axis when a change makes the pair invalid. |
| Item UI | Keep all eight operation radios visible; disable incompatible ones (and impact radios vice-versa); append a sober incompatibility reason under the disabled option. |
| i18n | Reasons for the four forbidden cases (EN + pt-BR + es-ES); `i18n:check`. |
| Tests | `QueueRulesTest` (unit) + `TaskDraftTest` (API) + item component Vitest. |
| Version | `0.45.0` / `0.45.0+dev`. |
| Data | No edits to `t1_minitest_*` / `veredito_minitest_vazio`; cite `minitest-minioracle.csv` only as didactic reference. |

## Out of scope

- Changing stored codes or precedence order; rewriting production CSVs; cloud / 1.0.
