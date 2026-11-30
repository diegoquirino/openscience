# Plan: 044-sync-scroll-after-note

**Branch**: `044-sync-scroll-after-note` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

## Summary

Synced scroll for Before/After panes; regenerate-all / substitute-After note on the operation panel. Version **0.44.0**.

## Technical approach

| Area | Change |
|---|---|
| Directive | Standalone `appSyncScroll` on `.columns`: bind `.usecase` panes; mirror `scrollTop`/`scrollLeft` without feedback loops. |
| Item UI | Apply directive on Change and Test suite column groups; operation note with `@@item.operation.afterNote`. |
| i18n | EN source + pt-BR / es-ES; `i18n:check`. |
| Version | `0.44.0` / `0.44.0+dev`. |

## Out of scope

- Sync inside enlarge dialogs; redesign of operation options; cloud / 1.0.
