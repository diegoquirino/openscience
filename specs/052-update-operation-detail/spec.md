# Feature Specification: UPDATE operation — new and/or old detail

**Feature Branch**: `cursor/update-operation-wording-a4fd` (Spec Kit **052**)

**Created**: 2026-12-17

**Status**: Complete

**Input**: The **Update** / **Atualizar** / **Actualizar** maintenance-operation explanation MUST end by saying the expected result may need to **mention a new detail and/or remove an old detail** (not only cite a new detail). Short label and stored code `UPDATE` unchanged. Version **0.52.0**.

**Depends on**: 038, 012

## Mapping (inventory)

| Locale | Today (end of UPDATE explanation) | Gap |
|---|---|---|
| en-US | `…needs to mention a new detail.` | Must add **and/or remove an old detail** |
| pt-BR | `…precisa citar um detalhe novo.` | Must add **e/ou remover um detalhe antigo** |
| es-ES | `…debe mencionar un detalle nuevo.` | Must add **y/o eliminar un detalle antiguo** |

## User Scenarios

### US1 - Rater reads Update (P1)

1. Given the Maintenance operation panel in pt-BR, When the rater reads **Atualizar**, Then the explanation ends with citing a new detail **and/or** removing an old detail.
2. Given en-US / es-ES, When the same option is shown, Then the same meaning appears in that locale.
3. Given the short label, When shown, Then it remains Update / Atualizar / Actualizar; stored code remains `UPDATE`.

## Requirements

- **FR-001**: Update EN `$localize` source in `question-texts.ts` and XLF `source`/`target` (pt-BR, es-ES) for `item.operation.UPDATE` only.
- **FR-002**: Keep e2e `appendix-texts.ts` and Appendix B.2 rows in `001-oracle-labeling` aligned with the new ending (other operations untouched).
- **FR-003**: App version **0.52.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: UI and e2e appendix texts for UPDATE contain the new-detail **and/or** old-detail ending in all three locales.
- **SC-002**: ROADMAP 052 Complete at 0.52.0; staging clean for manual test.

## Assumptions

- User PT “detalhe nome” is treated as **detalhe novo** (typo), parallel to “detalhe antigo”.
- Wording stays intermediate English / Spec 038 generic style (no “test case” / “scenario” in the live UI string).
