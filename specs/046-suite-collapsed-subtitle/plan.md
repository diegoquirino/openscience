# Plan: 046-suite-collapsed-subtitle

**Branch**: `046-suite-collapsed-subtitle` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Collapse the Test suite panel by default and add a short regenerate-all subtitle under its title. Version **0.46.0**.

## Technical approach

| Area | Change |
|---|---|
| Item UI | Remove `expanded` from `data-testid="panel-tests"`; add `mat-panel-description` with `@@item.suite.regenerateNote`. |
| Copy (EN source) | `Simulation of the regenerate-all approach (rebuild everything from scratch).` |
| i18n | pt-BR / es-ES targets; `i18n:check`. |
| Tests | Vitest: panel collapsed (`expanded` false / no `.mat-expanded`); subtitle present; adjust “six panels open” assertion. |
| Version | `0.46.0` / `0.46.0+dev` (frontend, backend, compose default). |

## Contracts

No API/HAL changes.

## Out of scope

- Changing the 044 operation After note; suite content/marking; cloud / 1.0.
