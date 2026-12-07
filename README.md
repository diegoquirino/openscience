# BZC — Historical Use Cases in CLARET

This directory contains **historical use cases from the BZC system**, an industrial e-commerce logistics system developed in cooperation with Viceri Solution Ltda, organized by version (7 tagged snapshots, `v1.0` to `v1.6`), and **specified in CLARET format**, together with the MBT test suites generated from them.

These artifacts are part of the open science package for the doctoral research conducted by **Carlos Diego Quirino Lima** at the **Federal University of Campina Grande (UFCG)**, under the supervision of Professors **Everton L. G. Alves** and **Wilkerson L. Andrade**.

## Software Identification

| Field | Information |
|---|---|
| **Software** | BZC (named `Bazooca` in the CLARET specifications) |
| **Originating institution** | Viceri Solution Ltda (industrial partner of the UFCG research laboratory) |
| **Description** | System for optimizing e-commerce logistics activities, as described in the studies cited below. The specifications cover terminals, e-commerce accounts, picking, and the handling of electronic fiscal documents (DANFE, CT-e, NFS-e) |
| **Official repository** | Not public. This package is not an official distribution of BZC. |
| **Original artifacts** | Use case specifications in CLARET notation and the MBT test suites generated from them, kept by the development team in a version control repository |
| **License** | No license statement is associated with the original artifacts. See the note on authorization below. |

## Content and Purpose

The artifacts in this directory include:

- use case specifications in CLARET format, in `src/` (55 use cases in the latest snapshot, `v1.6`);
- the evolution of those specifications across 7 tagged snapshots (`bzc-study_v1.0` to `bzc-study_v1.6`);
- ground-truth MBT test suites, test models, and TestLink exports generated from each snapshot, in `output/` (333 test cases in `v1.6`);
- preservation of the snapshot history, so that every edit between consecutive versions of a use case can be traced.

The number of use cases and of test cases per snapshot is: `v1.0` 26 and 163; `v1.1` 26 and 163; `v1.2` 37 and 249; `v1.3` 39 and 255; `v1.4` 42 and 265; `v1.5` 54 and 334; `v1.6` 55 and 333.

This artifact set supports the analysis of the sequential evolution of requirements and its impacts on test artifacts. In the associated research, the material is used to investigate how **Large Language Models (LLMs)** can reduce the unnecessary discarding of **Model-Based Testing (MBT)** test cases as requirements evolve.

BZC is one of the five multi-version subject systems of the associated experiment. It complements the open benchmark (iTrust2) and the data provided by the Court of Justice of Paraíba (TJPB) with an industrial system from the private sector.

### Repository layout

| Path | Content |
|---|---|
| `src/` | Use case specifications in **CLARET** format (`.claret`), one file per use case, at the latest tagged version |
| `output/alts/` | Annotated Labeled Transition System (ALTS) models (`.alts`) generated from the CLARET files |
| `output/tgf/` | Graph models (`.tgf`), plain and annotated |
| `output/txt/`, `output/xlsx/`, `output/docx/`, `output/odt/` | Ground-truth (`--GT-`) test suites, plus one consolidated `all_usecases` file per format |
| `output/xml/` | The same test suites in TestLink import format |

The test suites were generated with [`claret-generator`](https://github.com/diegoquirino/openscience/tree/claret-generator) (suite type *Reduced — Greedy Heuristic, Transition Coverage*). Every snapshot is published as a commit and as a tag named `<branch>_vX.Y`, which is how the experimental pipeline pins each version.

### Use cases in the latest snapshot (`v1.6`)

The 55 use cases are named after the actor and the operation. Their distribution, with the number of test cases in the latest suite, is:

| Actor in the use case name | Use cases | Test cases |
|---|---:|---:|
| Administrador | 33 | 225 |
| Administrador De Ecommerce | 7 | 47 |
| Operador De Terminal | 8 | 34 |
| Operador De Ecommerce | 4 | 15 |
| Usuário (login and logout) | 2 | 9 |
| Parceiro | 1 | 3 |
| **Total** | **55** | **333** |

The branch is named `bzc-study`. Its earlier commit messages refer to it as `viceri-study`, after the partner company.

## Provenance and Attribution

BZC was developed in the context of a research cooperation between the UFCG research laboratory (SPLab) and Viceri Solution Ltda. In the studies that first analyzed it (listed below), the development team used Scrum, specified use cases in CLARET, generated MBT suites from them, and kept all use case updates and test suites in a version control repository, which the researchers mined to trace each model change. The version-based organization of this package and the generation of the test suites were carried out within the scope of this research, exclusively for academic and scientific purposes.

This directory **does not constitute an official distribution of BZC**. The converted and generated artifacts should be understood as materials derived from the originals provided by the authors of the studies listed below.

The original BZC data used in this package were provided by the authors of the two studies listed below, who collected them in the context of their research cooperation with Viceri Solution Ltda.

The two studies below report BZC with 15 use cases and 37 versions. The snapshot history published here (up to 55 use cases, 7 snapshots) differs from those counts because its snapshots were formed by pairing the original commits by date; consequently, the number of versions and of use cases per snapshot does not match the figures reported in the papers.

When reusing these artifacts, we kindly ask that you:

1. properly cite the studies that describe BZC and its use case history, and Viceri Solution Ltda as the originating institution;
2. preserve the applicable credits, notices, and terms;
3. also cite this open science package and its corresponding publications;
4. identify the versions (tags) of the artifacts used, whenever possible, to support reproducibility.

**Original sources:**

> Silva, A. G. F.; Andrade, W. L.; Alves, E. L. G. *A Study on the Impact of Model Evolution in MBT Suites*. In: III Brazilian Symposium on Systematic and Automated Software Testing (SAST '18), September 17–21, 2018, São Carlos, Brazil. ACM, New York, NY, USA, 2018. 8 pages.  
> [https://doi.org/10.1145/3266003.3266009](https://doi.org/10.1145/3266003.3266009)

> Diniz, T.; Alves, E. L. G.; Silva, A. G. F.; Andrade, W. L. *Reducing the Discard of MBT Test Cases using Distance Functions*. In: XXXIII Brazilian Symposium on Software Engineering (SBES 2019), September 23–27, 2019, Salvador, Brazil. ACM, New York, NY, USA, 2019. 10 pages.  
> [https://doi.org/10.1145/3350768.3350790](https://doi.org/10.1145/3350768.3350790)

## Acknowledgments

We thank **Viceri Solution Ltda** and the members of its development team for the cooperation with UFCG that made it possible to study the evolution of a real industrial system and its use cases.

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
