# Plan: 048-consent-official-draft-marks

**Branch**: `048-consent-official-draft-marks` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

When `consentOfficial` is true, strip known TCLE fixture/draft watermarks from the consent text served to participants (and reference link). Version **0.48.0**.

## Technical approach

| Area | Change |
|---|---|
| Domain | `ConsentDraftMarkStripper` (pure function): remove known title suffixes, draft disclaimers, internal mark; collapse blank lines. |
| ConsentService | Pass `row.text()` through stripper when `settings.consentOfficial()`. |
| Admin UI / i18n | Update official-flag hint (en source + pt-BR / es-ES). |
| Tests | Unit tests for stripper; API test official on/off on consent `text`. |
| Version | `0.48.0` / `0.48.0+dev` (pom, package.json, compose, write-build-info). |

## Out of scope

- Flyway rewrite of stored fixture bodies; cloud / 1.0; changing ethics status phrases; auto-publishing a new consent version.
