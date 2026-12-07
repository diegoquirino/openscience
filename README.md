# SIGEPE Ações Judiciais — Historical Use Cases Released via Access to Information (LAI), in CLARET

This directory contains **historical use cases from the Ações Judiciais module of SIGEPE** (Sistema de Gestão de Pessoas do Governo Federal), obtained from the Brazilian Ministry of Management and Innovation in Public Services (MGI) through a request under the Access to Information Law (LAI), organized by version (3 tagged snapshots, `v1.0` to `v3.0`), and **converted to CLARET format**, together with the MBT test suites generated from them.

These artifacts are part of the open science package for the doctoral research conducted by **Carlos Diego Quirino Lima** at the **Federal University of Campina Grande (UFCG)**, under the supervision of Professors **Everton L. G. Alves** and **Wilkerson L. Andrade**.

## Software Identification

| Field | Information |
|---|---|
| **Software** | SIGEPE — Sistema de Gestão de Pessoas do Governo Federal, Ações Judiciais module |
| **Originating institution** | Ministério da Gestão e da Inovação em Serviços Públicos (MGI), Brazil |
| **Description** | Structuring personnel management system of the Brazilian federal Executive Branch. The Ações Judiciais module handles court actions and decisions that affect federal personnel records and payroll |
| **Original repository** | IBM Engineering Requirements Management DOORS Next, on the ALM platform operated by Serpro (internal network, restricted access). Not publicly accessible |
| **Original authoring** | Specifications written by Serpro following its own methodology |
| **Original artifacts** | Plain-text excerpts exported by MGI: one consolidated `.pdf` and one `.zip` with one `.txt` file per version |
| **License** | No license statement was included in the released files. The documents were obtained through a public-information request (LAI). |

## Content and Purpose

According to MGI, the module's repository holds 92 artifacts classified as use cases, created from 23/10/2012 onwards, each with successive revisions. The full set was not released. After an appeal, MGI released a scoped excerpt, which is what this branch contains:

- **10 use cases**, chosen by MGI among those whose text is complete in all three versions and that required the fewest redactions;
- **3 successive versions** of each use case, identified by MGI as "Versão 1", "Versão 2" and "Versão 3" (oldest to newest), which correspond to the snapshots `v1.0`, `v2.0` and `v3.0`;
- only the sections use case name, pre-conditions, main flow, alternative flows, exception flows and post-conditions, when present.

The artifacts in this directory include the 10 use cases in CLARET format, in `src/`, and the ground-truth MBT test suites, test models, and TestLink exports generated from each snapshot, in `output/`. The suites hold 49 test cases in `v1.0`, 53 in `v2.0`, and 53 in `v3.0`. Unlike the CNES package, the version numbers here are chronological.

### Use cases in the latest snapshot (`v3.0`)

| # | CLARET file (`src/`) | Use case | Latest rev. | Alt. flows | Exc. flows | Test cases |
|---:|---|---|---:|---:|---:|---:|
| 01 | `UC01ExibirResumoDaAcaoJudicial.claret` | CDU-Exibir Resumo da Ação Judicial | 3.0 | 3 | 0 | 4 |
| 02 | `UC02ManterObjeto.claret` | Manter Objeto | 3.0 | 6 | 5 | 12 |
| 03 | `UC03ManterSolicitacaoDeInformacao.claret` | Manter Solicitação de Informação | 3.0 | 4 | 2 | 7 |
| 04 | `UC04ResponderSolicitacaoDeInformacao.claret` | Responder Solicitação de Informação | 3.0 | 2 | 3 | 6 |
| 05 | `UC05ConsultarHistoricoDaAcaoJudicial.claret` | Consultar Histórico da Ação Judicial | 3.0 | 0 | 0 | 1 |
| 06 | `UC06ComplementarInformacoesDeAcaoJudicial.claret` | Complementar Informações de Ação Judicial | 3.0 | 1 | 1 | 3 |
| 07 | `UC07SinalizarExecucaoDeAcaoJudicial.claret` | Sinalizar Execução de Ação Judicial | 3.0 | 3 | 2 | 6 |
| 08 | `UC08CancelarConfirmacaoDeAcaoJudicial.claret` | Cancelar Confirmação de Ação Judicial | 3.0 | 6 | 3 | 9 |
| 09 | `UC09AvaliarRetiradaDeCriticasDoSistema.claret` | Avaliar Retirada de Criticas do Sistema | 3.0 | 1 | 0 | 2 |
| 10 | `UC10PreencherDadosDeExcecaoNoCadastro.claret` | CDU-Preencher Dados de Exceção no Cadastro | 3.0 | 1 | 2 | 3 |

The spelling `Criticas` (without the accent) is as it appears in the released text.

### Redactions and markers

As requested in the appeal and based on arts. 7, § 2, and 31 of Lei nº 12.527/2011, MGI removed names of those who wrote, reviewed or approved the documents, dates, request numbers, internal artifact and revision identifiers, and other metadata; passages on access control and on integration with other systems and components; and screens and their internal numbering. The removals appear in the CLARET files as the markers below, which were kept as released (occurrences counted by MGI's consolidated PDF):

| Marker | Meaning | Occurrences |
|---|---|---:|
| `[trecho omitido: controle de acesso]` | Passage on access control removed | 24 |
| `[trecho omitido: integração]` | Passage on integration with other systems removed | 45 |
| `[regra ou mensagem referenciada]` | The original step refers to a business rule or system message kept in another artifact, outside the released scope | 181 |

MGI states that the text of each version was kept as in the original working documents, including typos, incomplete sentences, truncated titles, duplicated passages, and references to steps or flows that do not exist in that version. These inconsistencies should not be attributed to this package. The revision date in the CLARET headers (`30/11/2026`) is not the original date of each version, because MGI removed the original dates.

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

These specifications were produced by Serpro for MGI and were released in response to a request under Brazil's Access to Information Law (Lei nº 12.527/2011):

- **Request:** Fala.BR NUP 18800.162285/2026-69, filed on 17/10/2026, asking for all use cases of the module with their version history
- **Body:** Ministério da Gestão e da Inovação em Serviços Públicos (MGI). The request was first filed with the Ministério da Fazenda and forwarded to MGI on 03/11/2026; the response deadline was extended on 23/11/2026
- **Initial answer:** 23/11/2026, recorded as partial access but with no documents released
- **Decision:** first-instance appeal granted on 30/11/2026 by the Secretário de Gestão de Pessoas (SGP/MGI), releasing the scoped excerpt described above
- **Requester:** Carlos Diego Quirino Lima, Ph.D. candidate at UFCG, who stated an academic, non-commercial purpose and the intention of publishing the material in this open science repository.

The conversion of the released text to CLARET, the organization by version, and the generation of the test suites were carried out within the scope of this research, exclusively for academic and scientific purposes.

This directory **does not constitute an official distribution of SIGEPE**. The converted artifacts should be understood as materials derived from the documents released in that LAI response. MGI remains the reference source for the official status of each specification.

When reusing these artifacts, we kindly ask that you:

1. properly cite the Ministério da Gestão e da Inovação em Serviços Públicos (MGI) as the originating institution, and Serpro as the author of the original specifications;
2. preserve any credits, notices, and terms present in the released documents;
3. also cite this open science package and its corresponding publications;
4. identify the use cases and versions used, to support reproducibility;
5. note that the released text is a redacted excerpt, so differences between versions reflect only the sections MGI released.

**Original source:**

> Ministério da Gestão e da Inovação em Serviços Públicos (Brazil). *SIGEPE — Módulo Ações Judiciais: use case excerpts (redacted)*. Specifications by Serpro. Released under the Access to Information Law, Fala.BR NUP 18800.162285/2026-69, 2026.

## Acknowledgments

We thank the **Ministério da Gestão e da Inovação em Serviços Públicos (MGI)**, in particular the **Secretaria de Gestão de Pessoas (SGP)**, for granting access to these specifications through the Access to Information Law, including the first-instance decision that released a scoped sample with successive versions.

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
