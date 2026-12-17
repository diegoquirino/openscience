# Plan: 049-flow-highlight-colors

**Branch**: `049-flow-highlight-colors` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Distinct CSS highlight tokens for entire alt/exc flow ADD/DEL (light green / light red) vs step edits (salmon before, blue after). Version **0.49.0**.

## Technical approach

| Area | Change |
|---|---|
| Helper | `editHighlightMode(kind, field)` → `step` \| `flow-add` \| `flow-remove` |
| Templates | Bind `highlight-before` / `highlight-after` / `highlight-flow-add` / `highlight-flow-remove` |
| SCSS | Salmon before; keep tertiary blue after; light-red remove; light-green add (shared item + dialog) |
| Dialog | Extend `UseCaseDialogData` with `highlightMode` from the item |
| Tests | item + dialog specs cover class pairing |
| Version | `0.49.0` / `0.49.0+dev` |

## Out of scope

- Pipeline mark generation; CLARET colors; cloud / 1.0.
