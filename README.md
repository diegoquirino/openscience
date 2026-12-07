# SAFF — Historical Use Cases in CLARET

This directory contains **historical use cases from the SAFF system**, an industrial system developed in cooperation with Ingenico do Brasil Ltda, organized by version (17 tagged snapshots, `v1.0` to `v2.6`), and **specified in CLARET format**, together with the MBT test suites generated from them.

These artifacts are part of the open science package for the doctoral research conducted by **Carlos Diego Quirino Lima** at the **Federal University of Campina Grande (UFCG)**, under the supervision of Professors **Everton L. G. Alves** and **Wilkerson L. Andrade**.

## Software Identification

| Field | Information |
|---|---|
| **Software** | SAFF |
| **Originating institution** | Ingenico do Brasil Ltda (industrial partner of the UFCG research laboratory) |
| **Description** | Information system that manages status reports of embedded devices (payment terminals), as described in the studies cited below |
| **Official repository** | Not public. This package is not an official distribution of SAFF. |
| **Original artifacts** | Use case specifications in CLARET notation and the MBT test suites generated from them, kept by the development team in a version control repository |
| **License** | No license statement is associated with the original artifacts. See the note on authorization below. |

## Content and Purpose

The artifacts in this directory include:

- use case specifications in CLARET format, in `src/` (22 use cases in the latest snapshot, `v2.6`);
- the evolution of those specifications across 17 tagged snapshots (`saff-study_v1.0` to `saff-study_v2.6`);
- ground-truth MBT test suites, test models, and TestLink exports generated from each snapshot, in `output/` (117 test cases in `v2.6`);
- preservation of the snapshot history, so that every edit between consecutive versions of a use case can be traced.

The test suites per snapshot are: 101 (`v1.0`–`v1.2`), 107 (`v1.3`–`v1.5`), 128 (`v1.6`), 122 (`v1.7`–`v1.8`), 118 (`v1.9`), 117 (`v2.0`), 115 (`v2.1`), 114 (`v2.2`), 113 (`v2.3`), 114 (`v2.4`–`v2.5`), and 117 (`v2.6`).

This artifact set supports the analysis of the sequential evolution of requirements and its impacts on test artifacts. In the associated research, the material is used to investigate how **Large Language Models (LLMs)** can reduce the unnecessary discarding of **Model-Based Testing (MBT)** test cases as requirements evolve.

SAFF is one of the five multi-version subject systems of the associated experiment. It complements the open benchmark (iTrust2) and the data provided by the Court of Justice of Paraíba (TJPB) with an industrial system from the private sector.

### Repository layout

| Path | Content |
|---|---|
| `src/` | Use case specifications in **CLARET** format (`.claret`), one file per use case, at the latest tagged version |
| `output/alts/` | Annotated Labeled Transition System (ALTS) models (`.alts`) generated from the CLARET files |
| `output/tgf/` | Graph models (`.tgf`), plain and annotated |
| `output/txt/`, `output/xlsx/`, `output/docx/`, `output/odt/` | Ground-truth (`--GT-`) test suites, plus one consolidated `all_usecases` file per format |
| `output/xml/` | The same test suites in TestLink import format |

The test suites were generated with [`claret-generator`](https://github.com/diegoquirino/openscience/tree/claret-generator) (suite type *Reduced — Greedy Heuristic, Transition Coverage*). Every snapshot is published as a commit and as a tag named `<branch>_vX.Y`, which is how the experimental pipeline pins each version.

### Use cases in the latest snapshot (`v2.6`)

| # | CLARET file (`src/`) | Use case | Alt. flows | Exc. flows | Test cases |
|---:|---|---|---:|---:|---:|
| 01 | `CRUDCliente.claret` | CRUD Cliente | 4 | 0 | 5 |
| 02 | `CRUDDiagnosticos.claret` | CRUD Diagnosticos | 6 | 0 | 6 |
| 03 | `CRUDDocumentos.claret` | CRUD Documents | 7 | 0 | 7 |
| 04 | `CRUDLaboratorios.claret` | CRUD Laboratorios | 5 | 0 | 6 |
| 05 | `CRUDSecao.claret` | CRUD Secoes | 1 | 0 | 2 |
| 06 | `CRUDSecuInfo.claret` | CRUD Secu Infos | 4 | 0 | 5 |
| 07 | `CRUDUsers.claret` | CRUD Users | 10 | 0 | 8 |
| 08 | `CombinandoExtracoesDiferentesPerfis.claret` | Combinando extracoes com diferente perfis | 0 | 0 | 1 |
| 09 | `DelecaoExtracoes.claret` | Delecao de Extracoes | 3 | 0 | 4 |
| 10 | `Estatisticas.claret` | Estatisticas | 4 | 0 | 5 |
| 11 | `ExtracaoLLT.claret` | Extracao em modo LLT | 0 | 6 | 6 |
| 12 | `ExtracaoOffline.claret` | Extracao Offline | 5 | 1 | 7 |
| 13 | `ExtracaoViaInterfaceMetrix.claret` | Extracao via Interface Matrix | 2 | 1 | 4 |
| 14 | `ExtracoesPorDiretorio.claret` | Realizacao Extracoes em modo diretorio e aplicando filtros | 8 | 0 | 9 |
| 15 | `Filtros.claret` | Filtro de Extracoes | 12 | 0 | 13 |
| 16 | `ListarUsuarios.claret` | Listar Usuarios | 3 | 0 | 3 |
| 17 | `LoginExtratorAdministrador.claret` | Login no extrator como Administrador | 3 | 2 | 6 |
| 18 | `LoginServidorAdministrador.claret` | Login no servidor como Administrador | 3 | 0 | 4 |
| 19 | `PesquisarExtracao.claret` | Pesquisar por extracao | 1 | 0 | 2 |
| 20 | `Settings.claret` | Settings | 3 | 0 | 4 |
| 21 | `VisualizacaoDeExtracoesEOutrasFeatures.claret` | Visualizacao de Extracoes e outras Features | 5 | 0 | 6 |
| 22 | `VisualizarEEditarConta.claret` | Visualizar e editando propria conta | 4 | 0 | 4 |

Use case names are reproduced as they appear in the CLARET files, including their original spelling (for example, `Matrix` in the title of the use case file named `ExtracaoViaInterfaceMetrix`).

## Provenance and Attribution

SAFF was developed in the context of a research cooperation between the UFCG research laboratory (SPLab) and Ingenico do Brasil Ltda. In the studies that first analyzed it (listed below), the development team used Scrum, specified use cases in CLARET, generated MBT suites from them, and kept all use case updates and test suites in a version control repository, which the researchers mined to trace each model change. The version-based organization of this package and the generation of the test suites were carried out within the scope of this research, exclusively for academic and scientific purposes.

This directory **does not constitute an official distribution of SAFF**. The converted and generated artifacts should be understood as materials derived from the originals provided by the authors of the studies listed below.

The original SAFF data used in this package were provided by the authors of the two studies listed below, who collected them in the context of their research cooperation with Ingenico do Brasil Ltda.

The two studies below report SAFF with 13 use cases and 42 versions. The snapshot history published here (up to 22 use cases, 17 snapshots) differs from those counts because its snapshots were formed by pairing the original commits by date; consequently, the number of versions and of use cases per snapshot does not match the figures reported in the papers.

When reusing these artifacts, we kindly ask that you:

1. properly cite the studies that describe SAFF and its use case history, and Ingenico do Brasil Ltda as the originating institution;
2. preserve the applicable credits, notices, and terms;
3. also cite this open science package and its corresponding publications;
4. identify the versions (tags) of the artifacts used, whenever possible, to support reproducibility.

**Original sources:**

> Silva, A. G. F.; Andrade, W. L.; Alves, E. L. G. *A Study on the Impact of Model Evolution in MBT Suites*. In: III Brazilian Symposium on Systematic and Automated Software Testing (SAST '18), September 17–21, 2018, São Carlos, Brazil. ACM, New York, NY, USA, 2018. 8 pages.  
> [https://doi.org/10.1145/3266003.3266009](https://doi.org/10.1145/3266003.3266009)

> Diniz, T.; Alves, E. L. G.; Silva, A. G. F.; Andrade, W. L. *Reducing the Discard of MBT Test Cases using Distance Functions*. In: XXXIII Brazilian Symposium on Software Engineering (SBES 2019), September 23–27, 2019, Salvador, Brazil. ACM, New York, NY, USA, 2019. 10 pages.  
> [https://doi.org/10.1145/3350768.3350790](https://doi.org/10.1145/3350768.3350790)

## Acknowledgments

We thank **Ingenico do Brasil Ltda** and the members of its development team for the cooperation with UFCG that made it possible to study the evolution of a real industrial system and its use cases. As stated in the studies above, this cooperation was partially supported under the Brazilian Informatics Law (Lei nº 8.248/1991).

We also thank the authors of the earlier studies, Anderson G. F. Silva and Thomaz Diniz, whose work with the industrial partners established the subject systems on which this research builds. The preservation and organization of these materials represent a valuable contribution to Software Engineering research and to open science.

## Open Science Repository

The artifacts, replication packages, results, and other materials associated with this research are available at:

[https://github.com/diegoquirino/openscience](https://github.com/diegoquirino/openscience)

## Contact

**Carlos Diego Quirino Lima**  
Ph.D. Candidate in Computer Science — UFCG  
Court of Justice of Paraíba — TJPB  

- [diegoquirino@copin.ufcg.edu.br](mailto:diegoquirino@copin.ufcg.edu.br)
- [diego.quirino@tjpb.jus.br](mailto:diego.quirino@tjpb.jus.br)
