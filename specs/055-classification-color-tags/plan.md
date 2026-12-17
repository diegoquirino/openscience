# Plan: 055-classification-color-tags

**Branch**: `cursor/admin-labels-preview-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Light pastel tags (dark text) for LOW/HIGH (larger) and TCM operations on the item screen; shared classes for reuse in 056. Version **0.55.0**.

## Technical approach

| Area | Change |
|---|---|
| Styles | Global `label-code-tag` + `impact-*` / `operation-*` pastels in `styles.scss` |
| Item UI | Wrap option labels; impact size bump |
| Tests | Assert classes on impact/operation labels |
| Version | `0.55.0` (staging after 056) |

## Color tokens (light bg / dark text)

| Code | Role |
|---|---|
| LOW | Soft green |
| HIGH | Soft red |
| KEEP | Soft teal |
| UPDATE | Soft blue |
| REMOVE | Soft coral |
| CREATE | Soft violet |
| MERGE | Soft indigo |
| SPLIT | Soft cyan |
| REASSIGN | Soft amber |
| FLAG | Soft yellow |

## Out of scope

- Rewording explanations; changing pair rules; cloud / 1.0.
