---
name: ucs-to-claret
description: Locates natural language Use Case Specifications (UCS) across a set of directories (d1, ..., dx), transforms them into valid .claret specifications while strictly preserving the exact textual wording of each step and adhering to CLARET notation grammar and Golden Rule alternation (with business rules mapped to alternative and exception flows), and outputs them into claret_src/ organized in subdirectories respective to their version (e.g. claret_src/v1/, claret_src/v2/).
---

# ucs-to-claret — Natural Language UCS to CLARET Specification Translator

Translates Use Case Specifications (UCS) written in natural language (Markdown/Text) into formal, syntactically valid **CLARET** (`.claret`) specifications ready for Model-Based Testing (MBT) test suite generation.

---

## ⚙️ Workflow Architecture & Process Diagram

```mermaid
graph TD
    subgraph Inputs ["Natural Language UCS Sources"]
        D1["Directory d1 (e.g. v1/docs/)"]
        DX["Directory dx (e.g. vx/docs/)"]
        MD["Markdown / Text UCS Files<br/>(# UC1 ... ## Main Flow ... ## Sub-flows)"]
        D1 & DX --> MD
    end

    subgraph TranslatorEngine ["Translation & Normalization Engine"]
        EXTRACT["Parse UCS Metadata, Actors, Links & Sections"]
        TEXT["Preserve Immutable Verbatim Original Steps<br/>(1-to-1 step utilization; zero merging/editing)"]
        REQS["Map Triggers / Related Use Cases<br/>-> requirements '...' Clauses"]
        RULES["Map Validation/Format Constraints<br/>-> Exception & Alternative Flows"]
        GOLDEN["Enforce Golden Rule Alternation<br/>(Reflexive Intermediate Steps for Actor &harr; System)"]
        EXTRACT --> TEXT --> REQS --> RULES --> GOLDEN
    end

    subgraph OutputDestination ["Target Repository Structure"]
        VERSIONED["claret_src/<br/>(Subdirectories per version: v1/, v2/, ...)"]
        SPEC["PascalCase .claret Files<br/>(e.g. UC1UserFunctionality.claret)"]
        VERSIONED --> SPEC
    end

    subgraph ValidationEngine ["MBT Compiler & Validator"]
        JAR["claret-generator.jar<br/>(Java 26 Runtime)"]
        TESTS["Verified MBT Models & Test Suites<br/>(tgf, xlsx, docx, txt, xml)"]
        JAR --> TESTS
    end

    MD --> TranslatorEngine
    GOLDEN --> VERSIONED
    SPEC --> JAR
```

---

## 📋 Core Behavioral Guarantees & Constraints

1. **Immutable Verbatim Original Steps**:
   - The text of every original step from the natural language specification **must never be altered, rephrased, shortened, or merged with another step**.
   - Only newly synthesized reflexive intermediate steps may be authored; original steps only strip their leading step-number label (e.g. `P1.`, `P1.1.`, `A1.1.`, `E1.2.`), remove flow-branch tags (like `[S1]`, `[A1]`, `[E1]`) once converted to `af[...]`/`ef[...]`, normalize internal double quotes (`"` / `“` / `”` &rarr; `'`), and join multi-line continuations of that same step onto one line.

2. **Complete 1-to-1 Step Utilization**:
   - **Every numbered step and numbered sub-step** across the main flow, alternative flows, and exception flows **must appear individually as its own `step`** in the generated `.claret` file.
   - Merging consecutive same-party steps into one step or dropping any original step is prohibited.

3. **The Golden Rule (Strict Alternation via Reflexive Intermediate Steps)**:
   - Steps must strictly alternate between actor actions and system responses:
     ```claret
     step 1 <actorId> "<user action>" af[...]
     step 2 system "<system response>" ef[...]
     step 3 <actorId> "<user action>"
     step 4 system "<system response>"
     ```
   - Consecutive steps performed by the same party are prohibited. Whenever a flow starts with `system` (in `basic` or `alternative`), or two consecutive original steps share the same party (`system -> system` or `actor -> actor`), insert a **reflexive, fluent intermediate step** of the opposite party that reuses the domain words/objects of the generating step so the entire use case reads naturally and coherently.
   - `basic`: Must start with an actor step, end with a system step, and strictly alternate (`2k` steps).
   - `af` (Alternative Flows): Must branch from an actor step in the basic flow (`af[n]`), start with an actor step, and strictly alternate (`actor <-> system`).
   - `ef` (Exception Flows): Must branch from a system step in the basic flow (`ef[n]`), start with a system step, end with a system step, and strictly alternate (`system -> actor -> system`, odd step count). If `E#.1` describes an actor action or condition, prepend a reflexive `system` detection step so `step 1` is `system` while keeping `E#.1` verbatim as `step 2 <actorId>`.
   - `bs` (Return Step in Alternative Flow): If an alternative flow ends with an actor action, it returns to a system step in basic flow (`bs 2` or `bs 4`). If it ends with a system step, it returns to an actor step.

4. **Triggers & Related Use Case / Requirement Links (`requirements`)**:
   - Top-level triggers (such as `Gatilho`, `Este caso de uso é incluído por...`, `Este caso de uso faz extensão de...`, or `Este caso de uso é invocado...`) represent links to related requirements or use cases and **must be placed in `requirements "..."` clause(s)** inside `usecase "..." { ... }` (after `version ...` and before `actor ...`), rather than being folded into flow steps.

5. **Handling Business Rules & Constraints**:
   - Rules specifying error conditions, format validation (e.g. Section Data Format), timeouts, or lockouts are mapped to **`exception` flows** (`ef[...]`).
   - Rules specifying alternate user choices (e.g. deleting instead of adding, choosing another mode) are mapped to **`alternative` flows** (`af[...]`).

6. **Versioned Subdirectory Output Structure**:
   - Translated `.claret` files are saved into version-specific subdirectories under `claret_src/` (e.g. `claret_src/v1/`, `claret_src/v2/`), ensuring isolation across releases.
   - When input files reside in a flat directory with Windows-style revision suffixes (`(nenhum)`, `(1)`, `(2)`, ...), versions are aligned automatically as `(nenhum)` &rarr; `v1/`, `(1)` &rarr; `v2/`, `(2)` &rarr; `v3/`, etc., and identical `.md` content hashes reuse the previously generated `.claret` output.
   - Files are named in PascalCase with technical acronym preservation (e.g. `UC1UserFunctionality.claret`, `UC2AuthenticateUsers.claret`).

7. **Automatic In-Place Document Pre-Conversion (`doc_to_markdown.py`)**:
   - Non-Markdown documents (`.docx`, `.odt`, `.pdf`, `.html`, `.htm`, `.rtf`) discovered in `--dirs` are automatically converted to Markdown **in the exact same folder, with the exact same filename stem and `.md` extension** before `ucs_to_claret.py` runs (unless `--no-convert` is passed).

---

## 1. Native Agent-Driven Workflow (Recommended)

When an LLM agent executes this skill:

1. **Locate Natural Language UCS Files**:
   - Identify directories provided by user (e.g. `v1/docs`, `v2/docs`, etc.).
   - Scan for files matching `UC*.md`, `*usecase*`, or containing `# UC` headings.

2. **Execute Automated Translator**:
   ```bash
   python claret-version-control-system/.claude/skills/ucs-to-claret/scripts/ucs_to_claret.py \
     --dirs v1/docs \
     --output-dir claret_src \
     --system-name iTrust2 \
     --version 1.0
   ```

3. **Verify Generated `.claret` Files**:
   - Verify that `.claret` files reside in `claret_src/<version>/` (e.g. `claret_src/v1/`, `claret_src/v2/`).
   - Confirm that the validator compiled all specifications with `claret-generator.jar` without syntax errors.

---

## 2. Standalone CLI Invocation (Automated / Headless)

```bash
# Translate all UCS files from v1/docs into claret_src/ with automatic validation
python claret-version-control-system/.claude/skills/ucs-to-claret/scripts/ucs_to_claret.py \
  --dirs v1/docs \
  --output-dir claret_src \
  --system-name iTrust2

# Translate multiple version directories into versioned subdirectories
python claret-version-control-system/.claude/skills/ucs-to-claret/scripts/ucs_to_claret.py \
  --dirs v1/docs v2/docs v3/docs \
  --output-dir claret_src \
  --clean
```

### Parameters

- `--dirs`: (Required) One or more directory paths or file paths containing natural language UCS files (`.md`, `.txt`, `.docx`, `.odt`, `.pdf`, `.html`, `.rtf`).
- `--output-dir`: (Optional) Output directory. Defaults to `claret_src`. Files are saved into versioned subdirectories (e.g. `claret_src/v1/`).
- `--system-name`: (Optional) System identifier for `systemName` clause (auto-detected if omitted).
- `--version`: (Optional) Version string for use case metadata (defaults to `1.0`, or auto-inferred from version directory / revision suffix).
- `--no-convert`: (Optional) Skip automatic in-place pre-conversion of `.docx`/`.odt`/`.pdf`/`.html`/`.rtf` documents to `.md`.
- `--overwrite-md`: (Optional) Overwrite existing `.md` files during document pre-conversion.
- `--no-validate`: (Optional) Skip compilation verification via `claret-generator.jar`.
- `--clean`: (Optional) Clean target `output-dir` before generation.

---

## 3. Reference Mapping Example

### Input: Natural Language Markdown UCS (`v1/docs/UC1.md`)
```markdown
# UC1 User Functionality

## 1.1 Preconditions
The iTrust2 Admin has authenticated themselves in the iTrust2 Medical Records system [UC3](uc3).

## 1.2 Main Flow
The admin selects the option to create a user [S1] or delete a user [S2].  A success message is displayed and the action is logged.

## 1.3 Sub-flows
  * [S1]: An Admin enters a user name, a password, confirm password, the role, and if the user is enabled (or active) in the system. The Admin presses the button to add the user [E1][E2].
  * [S2]: An Admin selects a user from the list of possible users, confirms the delete, and presses the button to delete the user.

## 1.4 Alternative Flows
  * [E1] The system prompts the Admin to correct the format of a required data field.
  * [E2] The password and repeated password must match or an error is displayed.
```

### Output: Formal CLARET Specification (`claret_src/UC1UserFunctionality.claret`)
```claret
systemName "iTrust2"
usecase "UC1 User Functionality" {
  version "1.0" type "Creation" user "Admin" date "30/10/2026"
  actor admin "Admin"
  preCondition "The iTrust2 Admin has authenticated themselves in the iTrust2 Medical Records system UC3."
  basic {
    step 1 admin "An Admin enters a user name, a password, confirm password, the role, and if the user is enabled (or active) in the system. The Admin presses the button to add the user." af[1]
    step 2 system "displays a success message and logs transaction" ef[1, 2]
  }
  alternative 1 "Delete user" {
    step 1 admin "An Admin selects a user from the list of possible users, confirms the delete, and presses the button to delete the user." bs 2
  }
  exception 1 "Invalid data field format" {
    step 1 system "prompts the Admin to correct the format of a required data field."
  }
  exception 2 "Password mismatch" {
    step 1 system "alerts that the password and repeated password must match or an error is displayed."
  }
  postCondition "A success message is displayed and the action is logged."
}
```

