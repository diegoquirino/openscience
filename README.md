# SISREG — Historical Use Cases Released via Access to Information (LAI), in CLARET

This directory contains **historical use cases from the SISREG system** (Sistema de Regulação), obtained from the Brazilian Ministry of Health through a request under the Access to Information Law (LAI), organized by version (5 tagged snapshots, `v1.0` to `v5.0`), and **converted to CLARET format**, together with the MBT test suites generated from them.

These artifacts are part of the open science package for the doctoral research conducted by **Carlos Diego Quirino Lima** at the **Federal University of Campina Grande (UFCG)**, under the supervision of Professors **Everton L. G. Alves** and **Wilkerson L. Andrade**.

## Software Identification

| Field | Information |
|---|---|
| **Software** | SISREG — Sistema de Regulação (referred to in the file names as SISREG III) |
| **Originating institution** | Ministério da Saúde (Brazil) — SEIDIGI / DATASUS |
| **Description** | System used in the Brazilian public health system for the regulation of health care (scheduling and authorization of procedures) |
| **Official repository** | Not included in the LAI response. This package is not an official distribution of SISREG. |
| **Original artifacts** | Use case specifications in Microsoft Word format (`.docx`), as released by the Ministry of Health |
| **License** | No license statement was included in the released files. The documents were obtained through a public-information request (LAI). |

## Content and Purpose

The Ministry of Health released several sets of SISREG documents: use case specifications organized by module (together with folders labeled by the originating body as discarded or not built), and a sample of ambulatory-module use cases with more than one historical version (31 `.docx` files, 7 use cases, 23 unique documents). **This branch contains only that version-history sample**, converted to CLARET. The remaining released documents were not converted.

The artifacts in this directory include:

- the 7 ambulatory-module use cases of the version-history sample, in CLARET format, in `src/` (9 files, see the note on naming variants below);
- 5 tagged snapshots (`sisreg-study_v1.0` to `sisreg-study_v5.0`) that follow the evolution of those use cases;
- ground-truth MBT test suites, test models, and TestLink exports generated from each snapshot, in `output/` (104 test cases in `v5.0`);
- preservation of the revision numbers recorded in the released documents, so that the evolution of each use case can be traced.

### Use cases in the latest snapshot (`v5.0`)

| # | CLARET file (`src/`) | Use case | Latest rev. | Alt. flows | Exc. flows | Test cases |
|---:|---|---|---:|---:|---:|---:|
| 01 | `SISREGIIIAmbulatorialUC029ManterProcedimentoAmbulatorial.claret` | UC029 – Manter Procedimento Ambulatorial | 2.0 | 4 | 6 | 11 |
| 02 | `SISREGIIIAmbulatorialUC037ManterAgenda.claret` | UC037 – Manter Agenda | 2.0 | 2 | 9 | 12 |
| 03 | `SISREGIIIAmbulatorialUC051ConsultarSolicitacoesMarcadasPeloRegulador.claret` | UC051 – Consultar Solicitações Marcadas Pelo Regulador | 3.0 | 3 | 6 | 10 |
| 04 | `SISREGIIIAmbulatorialUC053ConsultarSolicitacoesMarcadasFilaEspera.claret` | UC053 – Consultar Solicitações Marcadas Pela Fila de Espera | 2.0 | 2 | 7 | 10 |
| 05 | `SISREGIIIAmbulatorialUC053ConsultarSolicitacoesMarcadasPelaFilaDeEspera.claret` | UC053 – Consultar Solicitações Marcadas Pela Fila de Espera | 2.0 | 2 | 7 | 10 |
| 06 | `SISREGIIIAmbulatorialUC075ImportarProcedimentoAmbulatorial.claret` | UC075 – Importar Procedimento Ambulatorial | 2.0 | 8 | 5 | 12 |
| 07 | `SISREGIIIAmbulatorialUC171SolicitarAmbulatorial.claret` | UC171 – Solicitar Ambulatorial | 4.0 | 7 | 21 | 29 |
| 08 | `SISREGIIIAmbulatorialUC174VisualizarFichaAutorizacao.claret` | UC174 – Visualizar Ficha de Autorização | 4.0 | 4 | 0 | 5 |
| 09 | `SISREGIIIAmbulatorialUC174VisualizarFichaDeAutorizacao.claret` | UC174 – Visualizar Ficha de Autorização | 1.0 | 4 | 0 | 5 |

**Naming variants.** The release contains naming variants of the same use case (`SISREG-III_…` versus `SISREG_III_…`, `…Fila_Espera` versus `…Pela_Fila_de_Espera`, and `…Ficha_Autorizacao` versus `…Ficha_de_Autorizacao`). They were kept as released, so `UC053` and `UC174` each appear as two CLARET files. The test case total above therefore counts those two use cases twice; counted once, the latest suites hold 89 test cases.

In the released sample, a numeric suffix or a hyphen/underscore variation in a file name is **not** a chronological version number, and some differently named files are byte-for-byte identical. The revision numbers recorded inside the documents are used here. Each tag is one snapshot of the whole set: a use case keeps the revision of its last change in the snapshots in which it did not change.

This artifact set supports the analysis of the sequential evolution of requirements and its impacts on test artifacts. In the associated research, the material is used to investigate how **Large Language Models (LLMs)** can reduce the unnecessary discarding of **Model-Based Testing (MBT)** test cases as requirements evolve.

### Repository layout

| Path | Content |
|---|---|
| `src/` | Use case specifications in **CLARET** format (`.claret`), one file per use case, at the latest tagged version |
| `output/alts/` | Annotated Labeled Transition System (ALTS) models (`.alts`) generated from the CLARET files |
| `output/tgf/` | Graph models (`.tgf`), plain and annotated |
| `output/txt/`, `output/xlsx/`, `output/docx/`, `output/odt/` | Ground-truth (`--GT-`) test suites, plus one consolidated `all_usecases` file per format |
| `output/xml/` | The same test suites in TestLink import format |

The test suites were generated with [`claret-generator`](https://github.com/diegoquirino/openscience/tree/claret-generator) (suite type *Reduced — Greedy Heuristic, Transition Coverage*). Every snapshot is published as a commit and as a tag named `<branch>_vX.Y`, which is how the experimental pipeline pins each version.

## Provenance and Attribution

These specifications were produced for the Ministry of Health / DATASUS and were released in response to requests under Brazil's Access to Information Law (Lei nº 12.527/2011):

- **First request:** Fala.BR NUP 25072.061160/2026-50, filed on 16/09/2026 and asking for use cases of at least three DATASUS systems. It was answered on 22/09/2026 as a generic request, with guidance to name the systems.
- **Request that originated this material:** Fala.BR NUP 25072.065063/2026-36, filed on 06/10/2026 and naming CNES and SISREG; the response deadline was extended on 16/10/2026.
- **Appeals:** the first-instance appeal was answered on 16/11/2026; a second-instance appeal was filed on 17/11/2026.
- **Decision:** second-instance appeal granted on 23/11/2026 (SEI 0059528355), releasing the current CNES and SISREG use cases and a sample with historical versions.
- **Body:** Ministério da Saúde — SEIDIGI / DATASUS
- **Download of the released folder:** 24/11/2026
- **Requester:** Carlos Diego Quirino Lima, Ph.D. candidate at UFCG, who stated an academic, non-commercial purpose and the intention of publishing the material in this open science repository.

The original package was titled `RESPOSTA DA LAI - 25072.0650632026-36` and also contained the CNES use cases, which are published in the `cnes-study` branch. The conversion of the released `.docx` specifications to CLARET, the organization by version, and the generation of the test suites were carried out within the scope of this research, exclusively for academic and scientific purposes.

This directory **does not constitute an official distribution of SISREG**. The converted artifacts should be understood as materials derived from the documents released in that LAI response. The Ministry of Health / DATASUS remains the reference source for the official status of each specification.

The `user` attribute of the CLARET revision history (`version "..." type "..." user "..." date "..."`) was pseudonymized: the names of the civil servants and contractors that appeared in the released documents were replaced by stable pseudonyms (`author-01`, `author-02`, ...; the same person always maps to the same pseudonym), and values that were not person names (parsing artifacts) were replaced by `unknown`. All other content is unchanged.

Only the use cases (documents) with more than one evolutionary version in the released sample were selected and converted to CLARET, since single-version documents carry no evolution to analyze. The sample contains 23 unique released documents, from which 21 revisions were converted.

> **TODO (author to confirm before merging):** the revision date of `UC171` (revision `4.0`, first published in snapshot `v4.0` and carried unchanged into `v5.0`) is `06/12/2026`, the date of the conversion, instead of the date of the released document. UC171 has no revision in `v5.0` (its latest revision is `4.0`), so the midpoint between its `v3.0` and `v5.0` revision dates cannot be computed. Please provide the reference dates to use.

When reusing these artifacts, we kindly ask that you:

1. properly cite the Ministério da Saúde and DATASUS as the originating institution;
2. preserve any credits, copyright notices, and terms present in the original documents;
3. also cite this open science package and its corresponding publications;
4. identify the use cases, revisions, and tags used, to support reproducibility;
5. note that the released history is a sample and that file name variations are not by themselves version identifiers.

**Original source:**

> Ministério da Saúde (Brazil), Secretaria de Informação e Saúde Digital (SEIDIGI) / DATASUS. *SISREG — Sistema de Regulação: use case specifications*. Released under the Access to Information Law, Fala.BR NUP 25072.065063/2026-36, 2026.

## Acknowledgments

We thank the **Ministério da Saúde** and **DATASUS (SEIDIGI)** for granting access to these specifications through the Access to Information Law, including the second-instance decision that released the SISREG use cases and a sample with historical versions.

The preservation and organization of these materials represent a valuable contribution to Software Engineering research and to open science.

## Open Science Repository

The artifacts, replication packages, results, and other materials associated with this research are available at:

[https://github.com/diegoquirino/openscience](https://github.com/diegoquirino/openscience)

## Contact

**Carlos Diego Quirino Lima**  
Ph.D. Candidate in Computer Science — UFCG  
Court of Justice of Paraíba — TJPB  

- [diegoquirino@copin.ufcg.edu.br](mailto:diegoquirino@copin.ufcg.edu.br)
- [diego.quirino@tjpb.jus.br](mailto:diego.quirino@tjpb.jus.br)
