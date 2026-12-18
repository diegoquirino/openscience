# Plan: 060-official-prehomolog-marks

**Branch**: `cursor/official-tcle-prehomolog-marks-a4fd` | **Date**: 2026-12-18 | **Spec**: [spec.md](./spec.md)

## Summary

When `consentOfficial` is true, strip pre-homologation TCLE watermarks as well as the fixture marks of spec 048. Version **0.60.0**. Deploy to pre-homologation without wiping Cloud SQL.

## Technical approach

| Area | Change |
|---|---|
| Domain | Extend `ConsentDraftMarkStripper` with PREHOMOLOG title suffixes, pré-homologação disclaimers, and the adapted “Marcação interna” footer |
| Tests | Unit cases for pt-BR / en-US / es-ES prehomolog bodies |
| Version | `0.60.0` |

## Out of scope

- Rewriting the stored TCLE body; changing ethics status; cloud wipe; 1.0.
