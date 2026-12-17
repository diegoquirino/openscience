# Feature Specification: Whole-flow vs step edit highlight colors

**Feature Branch**: `049-flow-highlight-colors`

**Created**: 2026-12-17

**Status**: Complete

**Input**: On the item Change panel (and enlarge use-case / suite dialog), **creation or removal of an entire alternative or exception flow** MUST use light-red highlights on the before/removed side and light-green on the after/added side. **All other step (and similar) edit marks** MUST use salmon on before and keep the current blue on after. Display-only; version **0.49.0**.

**Depends on**: 035, 034, 040

## Mapping (inventory)

| Case | Today (035) | Gap |
|---|---|---|
| Step / title / block-of-steps / META edits | Before = system error red; After = tertiary blue | Before should be **salmon**, not strong error red |
| ADD `alt_flow_steps_block` / `exc_flow_steps_block` | Same after blue as step edits | After should be **light green** (creation) |
| DEL `alt_flow_steps_block` / `exc_flow_steps_block` | Same before error red as step edits | Before should be **light red** (removal), distinct from salmon step marks |
| Suite panel / enlarge | Same CSS classes | Must follow the same pairing |

## User Scenarios

### US1 - Whole-flow create/remove colors (P1)

1. Given an ADD item with field `alt_flow_steps_block` or `exc_flow_steps_block`, When edited lines show on the after/added column, Then they use a light-green whole-flow creation highlight (not the step-after blue).
2. Given a DEL item with field `alt_flow_steps_block` or `exc_flow_steps_block`, When edited lines show on the before/removed column, Then they use a light-red whole-flow removal highlight (not the step-before salmon).
3. Given Enlarge for those columns, When opened, Then the same whole-flow colors apply.

### US2 - Step and other edit marks (P1)

1. Given a MOD (or ADD/DEL that is not an entire alt/exc flow) with `<- edited` lines, When shown on before/origin, Then highlights use **salmon**.
2. Given the same item on after/target, When shown, Then highlights keep the **blue** after color from 035.
3. Given Enlarge, When opened for either side, Then the same step colors apply.

## Requirements

- **FR-001**: Entire-flow create/remove means `field ∈ {alt_flow_steps_block, exc_flow_steps_block}` and `kind ∈ {ADD, DEL}`.
- **FR-002**: Step-style marks (everything else with `<- edited`) use salmon before and blue after.
- **FR-003**: Apply in Change panel, Test suite panel, and use-case/suite enlarge dialog (pass highlight mode via dialog data).
- **FR-004**: No schema / pipeline / API change.
- **FR-005**: App version **0.49.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Component tests: whole-flow ADD → `highlight-flow-add` on target; whole-flow DEL → `highlight-flow-remove` on origin; step MOD → salmon before class + blue after class.
- **SC-002**: Staging: visual check on minitest ADD/DEL entire exception flow vs a step MOD.
- **SC-003**: ROADMAP 049 Complete at 0.49.0.

## Assumptions

- Basic `steps_block` create/remove keeps step colors (user asked only alternative/exception entire flows).
- Suite TXT lines for those items follow the same class rules driven by the item’s kind+field.
