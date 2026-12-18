# Implementation Plan: MIT footer and 1.0 promote gate

**Branch**: `024-release-1.0` | **Date**: 2026-11-21 | **Spec**: [spec.md](spec.md)

## Summary

Deliver the discreet MIT-style footer (`v{{ version }} · MIT License`) at app version **0.24.0**. After the explicit **promover a 1.0 e deploy** command, defaults become **1.0.0**.

## Technical approach

| Area | Change |
|---|---|
| Version defaults | After promote: pom, package.json/lock, compose, Dockerfile, SystemVersion.FALLBACK, write-build-info.mjs ? **1.0.0** |
| UI | `shell.component.html` / scss / spec; i18n units |
| Docs | ROADMAP 024 = footer + gate; feature.json |

## Environments

Local Docker staging; production Cloud Run only after explicit **promover a 1.0 e deploy**.
