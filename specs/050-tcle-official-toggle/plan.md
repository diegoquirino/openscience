# Plan: 050-tcle-official-toggle

**Branch**: `050-tcle-official-toggle` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Replace the native checkbox for `consentOfficial` with Angular Material `mat-slide-toggle`. Version **0.50.0**.

## Technical approach

| Area | Change |
|---|---|
| Admin UI | Import `MatSlideToggleModule`; bind `[(ngModel)]="consentOfficial"`; keep hint text |
| SCSS | Layout for toggle + label |
| Version | `0.50.0` / `0.50.0+dev` |

## Out of scope

- Moving the toggle off the e-mail settings page; API changes; cloud / 1.0.
