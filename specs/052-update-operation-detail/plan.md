# Plan: 052-update-operation-detail

**Branch**: `cursor/update-operation-wording-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Copy-only change to the UPDATE operation explanation in three locales. Version **0.52.0**.

## Technical approach

| Area | Change |
|---|---|
| `question-texts.ts` | New EN UPDATE explanation ending |
| XLF pt-BR / es-ES (+ local messages.xlf) | Matching `source`/`target` |
| `e2e/support/appendix-texts.ts` | Same strings for Playwright |
| `specs/001-oracle-labeling/spec.md` | Appendix B.2 UPDATE rows — ending only |
| Version | `0.52.0` / `0.52.0+dev` |

## Out of scope

- Other operations; impact texts; codes/labels; pipeline; cloud / 1.0.
