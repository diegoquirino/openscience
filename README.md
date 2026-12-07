# CNES — Historical Use Cases Released via Access to Information (LAI), in CLARET

This directory contains **historical use cases from the CNES system** (Cadastro Nacional de Estabelecimentos de Saúde), obtained from the Brazilian Ministry of Health through a request under the Access to Information Law (LAI), organized by version (12 tagged snapshots, `v1.0` to `v12.0`), and **converted to CLARET format**, together with the MBT test suites generated from them.

These artifacts are part of the open science package for the doctoral research conducted by **Carlos Diego Quirino Lima** at the **Federal University of Campina Grande (UFCG)**, under the supervision of Professors **Everton L. G. Alves** and **Wilkerson L. Andrade**.

## Software Identification

| Field | Information |
|---|---|
| **Software** | CNES — Cadastro Nacional de Estabelecimentos de Saúde |
| **Originating institution** | Ministério da Saúde (Brazil) — SEIDIGI / DATASUS |
| **Description** | National registry of health establishments used in the Brazilian public health system |
| **Official repository** | Not included in the LAI response. This package is not an official distribution of CNES. |
| **Original artifacts** | Use case specifications in Microsoft Word format (`.docx`), as released by the Ministry of Health |
| **License** | No license statement was included in the released files. The documents were obtained through a public-information request (LAI). |

## Content and Purpose

The Ministry of Health released two sets of CNES use cases: the current specifications (263 `.docx` files) and a sample of use cases that include more than one historical version (24 `.docx` files, covering 4 use cases, 20 unique documents). **This branch contains only that second set**, converted to CLARET. The 263 current specifications were not converted.

The artifacts in this directory include:

- the 4 use cases of the version-history sample, in CLARET format, in `src/`;
- 12 tagged snapshots (`cnes-study_v1.0` to `cnes-study_v12.0`) that follow the evolution of those use cases;
- ground-truth MBT test suites, test models, and TestLink exports generated from each snapshot, in `output/` (58 test cases in `v12.0`);
- preservation of the revision numbers recorded in the released documents, so that the evolution of each use case can be traced.

| Released use case | CLARET file | Latest revision | Revisions converted | Alt. flows | Exc. flows | Test cases (`v12.0`) |
|---|---|---:|---:|---:|---:|---:|
| `CNES_NET_EUC_0018` — Exibir Ficha de Estabelecimento | `Cnesneteuc0018ExibirFichaEstabelecimento.claret` | 11.0 | 5 | 5 | 0 | 6 |
| `CNES_NET_EUC_0019` — Consultar Profissional | `Cnesneteuc0019ConsultarProfissional.claret` | 2.0 | 2 | 9 | 1 | 11 |
| `CNES_PRD_EUC_0003` — Consistir Base Nacional | `Cnesprdeuc0003ConsistirBaseNacional.claret` | 9.0 | 8 | 2 | 7 | 10 |
| `CNES_SCNES_EUC_0031` — Manter Profissional | `Cnesscneseuc0031ManterProfissional.claret` | 2.0 | 2 | 10 | 21 | 31 |
| **Total** | | | **17** | **26** | **29** | **58** |

In the released sample, distinct copies of the same use case are told apart only by a Windows-style numeric suffix in the file name, which is **not** a chronological version number, and some differently named files are byte-for-byte identical. The revision numbers and dates used here are the ones recorded inside the documents. Each tag is one snapshot of the whole set: a use case keeps the revision of its last change in the snapshots in which it did not change, and `CNES_NET_EUC_0018` enters the history at `v2.0`.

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

The original package was titled `RESPOSTA DA LAI - 25072.0650632026-36` and also contained the SISREG use cases, which are published in the `sisreg-study` branch. The conversion of the released `.docx` specifications to CLARET, the organization by version, and the generation of the test suites were carried out within the scope of this research, exclusively for academic and scientific purposes.

This directory **does not constitute an official distribution of CNES**. The converted artifacts should be understood as materials derived from the documents released in that LAI response. The Ministry of Health / DATASUS remains the reference source for the official status of each specification.

The `user` attribute of the CLARET revision history (`version "..." type "..." user "..." date "..."`) was pseudonymized: the names of the civil servants and contractors that appeared in the released documents were replaced by stable pseudonyms (`author-01`, `author-02`, ...; the same person always maps to the same pseudonym), and values that were not person names (parsing artifacts) were replaced by `unknown`. All other content is unchanged.

Only the use cases (documents) with more than one evolutionary version in the released sample were selected and converted to CLARET, since single-version documents carry no evolution to analyze. The sample contains 20 unique released documents, from which 17 revisions were converted.

When reusing these artifacts, we kindly ask that you:

1. properly cite the Ministério da Saúde and DATASUS as the originating institution;
2. preserve any credits, copyright notices, and terms present in the original documents;
3. also cite this open science package and its corresponding publications;
4. identify the use cases, revisions, and tags used, to support reproducibility;
5. note that the released history is a sample and that the numeric suffix in a released file name is not by itself a version identifier.

**Original source:**

> Ministério da Saúde (Brazil), Secretaria de Informação e Saúde Digital (SEIDIGI) / DATASUS. *CNES — Cadastro Nacional de Estabelecimentos de Saúde: use case specifications*. Released under the Access to Information Law, Fala.BR NUP 25072.065063/2026-36, 2026.

## Acknowledgments

We thank the **Ministério da Saúde** and **DATASUS (SEIDIGI)** for granting access to these specifications through the Access to Information Law, including the second-instance decision that released the current CNES use cases and a sample with historical versions.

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
