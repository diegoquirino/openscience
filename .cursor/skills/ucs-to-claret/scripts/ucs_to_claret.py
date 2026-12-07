#!/usr/bin/env python3
"""
ucs_to_claret.py
================
Translates natural language Use Case Specifications (UCS) from source directories
into formal, valid .claret specification files.

Key Features & Behavioral Guarantees:
- Preserves the exact verbatim text of each step description.
- Enforces strict CLARET notation grammar and Golden Rule alternation (Actor <-> System).
- Transforms business rules and format constraints into alternative and exception flows.
- Automatically links deviation points (af, ef) and return steps (bs).
- Outputs translated .claret files into claret_src/ organized into subdirectories by version.
- Validates generated .claret files using claret-generator.jar (Java 26 runtime).

Usage:
  python ucs_to_claret.py --dirs <dir1> [dir2 ...] [--output-dir claret_src] [--validate]
"""

import os
import re
import sys
import hashlib
import shutil
import logging
import argparse
import unicodedata
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set, Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from doc_to_markdown import convert_documents_in_dirs, SUPPORTED_DOC_EXTENSIONS

# Dynamic resolution of claret-version-control-system root
def find_vcs_root() -> Path:
    curr = Path(__file__).resolve().parent
    while curr != curr.parent:
        if (curr / "scripts" / "claret_engine.py").exists():
            return curr
        curr = curr.parent
    cwd = Path.cwd()
    if (cwd / "claret-version-control-system" / "scripts" / "claret_engine.py").exists():
        return cwd / "claret-version-control-system"
    return Path.cwd()

VCS_ROOT = find_vcs_root()
SHARED_SCRIPTS = VCS_ROOT / "scripts"
if str(SHARED_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SHARED_SCRIPTS))

try:
    from claret_engine import (
        to_pascal_case_with_acronyms,
        get_java_cmd,
        get_claret_jar_path,
        run_claret_generator,
        logger
    )
except ImportError:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    logger = logging.getLogger("ucs_to_claret")

    def to_pascal_case_with_acronyms(text: str) -> str:
        clean = re.sub(r'[^a-zA-Z0-9]+', ' ', text).strip()
        words = clean.split()
        return "".join(w.capitalize() for w in words)

    def get_java_cmd() -> str:
        candidates = [
            Path(r"C:\Program Files\Java\jdk-26.0.1\bin\java.exe"),
            Path(r"C:\Program Files\Java\latest\bin\java.exe"),
            Path(r"C:\Program Files\Java\jdk-26\bin\java.exe"),
        ]
        for c in candidates:
            if c.exists():
                return str(c)
        return "java"

    def get_claret_jar_path() -> Path:
        cand = VCS_ROOT / "bin" / "claret-generator.jar"
        if cand.exists():
            return cand
        return Path("claret-generator.jar")

# ------------------------------------------------------------------------------
# Actor Identification & Normalization
# ------------------------------------------------------------------------------
def identify_actor(text: str, default_actor: str = "user") -> Tuple[str, str]:
    """Identifies actor key and display description based on sentence subject."""
    first_clause = text.split('.')[0].strip()
    first_words = " ".join(first_clause.split()[:8]).lower()

    # Prioritize subject at start of clause
    if re.search(r'\b(admin|administrator)\b', first_words):
        return ("admin", "Admin")
    if re.search(r'\b(patient)\b', first_words):
        return ("patient", "Patient")
    if re.search(r'\b(hcp|health care provider|doctor|physician)\b', first_words):
        return ("hcp", "Health Care Provider (HCP)")
    if re.search(r'\b(unregistered user)\b', first_words):
        return ("unregisteredUser", "Unregistered User")
    if re.search(r'\b(user)\b', first_words):
        return ("user", "User")

    # Fallback to general clause search if subject wasn't in first few words
    lower_clause = first_clause.lower()
    if re.search(r'\b(hcp|health care provider|doctor)\b', lower_clause):
        return ("hcp", "Health Care Provider (HCP)")
    if re.search(r'\b(admin|administrator)\b', lower_clause):
        return ("admin", "Admin")
    if re.search(r'\bpatient\b', lower_clause):
        return ("patient", "Patient")
    if re.search(r'\buser\b', lower_clause):
        return ("user", "User")

    return (default_actor, default_actor.capitalize())

def clean_step_text(text: str) -> str:
    """Cleans citation brackets like [S1], [E1] and html tags while strictly preserving verbatim prose."""
    cleaned = re.sub(r'\[\s*[SEEA]\d+\s*\]', '', text)
    cleaned = re.sub(r'\[\s*UC\d+\s*\](?:\([^)]*\))?', '', cleaned, flags=re.I)
    cleaned = re.sub(r'\[\s*\([^)]*\)\s*\]', '', cleaned)
    cleaned = re.sub(r'<[^>]+>', '', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    cleaned = cleaned.replace('"', "'")
    return cleaned

# ------------------------------------------------------------------------------
# Use Case Specification Data Structures
# ------------------------------------------------------------------------------
class ParsedStep:
    def __init__(self, actor: str, action: str, af_refs: Optional[List[int]] = None, ef_refs: Optional[List[int]] = None, bs_ref: Optional[int] = None):
        self.actor = actor
        self.action = action
        self.af_refs: List[int] = af_refs or []
        self.ef_refs: List[int] = ef_refs or []
        self.bs_ref: Optional[int] = bs_ref

class ParsedFlow:
    def __init__(self, flow_id: int, title: str):
        self.flow_id = flow_id
        self.title = title
        self.steps: List[ParsedStep] = []

class NaturalLanguageUCS:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.raw_content = ""
        self.uc_id: str = ""
        self.uc_name: str = ""
        self.system_name: str = "iTrust2"
        self.precondition: str = ""
        self.postcondition: str = ""
        self.main_flow_text: str = ""
        self.sub_flows: Dict[str, str] = {}
        self.alt_flows: Dict[str, str] = {}
        self.data_formats: List[str] = []
        self.rules: List[str] = []
        # Structured table UCS fields (e.g., DATASUS / CNES Markdown tables)
        self.is_table_ucs: bool = False
        self.base_stem: str = re.sub(r'\s*\(\d+\)\s*$', '', file_path.stem).strip()
        self.requirements: List[str] = []
        self.actors_declared: Dict[str, str] = {}
        self.doc_user: str = "Admin"
        self.doc_date: str = "30/10/2026"
        self.basic_rows: List[Tuple[int, str, str, str, str]] = []
        self.alt_tables: List[Tuple[str, List[Tuple[int, str, str, str, str]]]] = []
        self.exc_tables: List[Tuple[str, List[Tuple[int, str, str, str, str]]]] = []


def _to_ascii_camel_case(name: str, fallback: str = "usuario") -> str:
    """Converts an actor display name (possibly accented) to an ASCII camelCase CLARET actorId."""
    nfkd = unicodedata.normalize("NFKD", name or "")
    ascii_str = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    words = [w for w in re.split(r'[^a-zA-Z0-9]+', ascii_str) if w]
    if not words:
        return fallback
    first = words[0].lower()
    rest = [w.capitalize() for w in words[1:]]
    ident = first + "".join(rest)
    if ident.lower() == "system":
        return fallback
    return ident


def _clean_claret_str(text: str) -> str:
    """Normalizes quotes and collapses whitespace while preserving verbatim Portuguese/English prose."""
    s = (text or "").replace('\\|', '|')
    s = s.replace('“', "'").replace('”', "'").replace('"', "'")
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def _split_md_row(line: str) -> List[str]:
    """Splits a GFM Markdown table row respecting escaped pipes (\\|)."""
    stripped = line.strip()
    if stripped.startswith('|'):
        stripped = stripped[1:]
    if stripped.endswith('|') and not stripped.endswith('\\|'):
        stripped = stripped[:-1]
    cells = re.split(r'(?<!\\)\|', stripped)
    return [c.replace('\\|', '|').strip() for c in cells]


def _is_md_separator_row(cells: List[str]) -> bool:
    return bool(cells) and all(re.match(r'^:?-{2,}:?$', c.strip()) or c.strip() == '' for c in cells)


_SYSTEM_STEP_PREFIX_RE = re.compile(
    r'^(?:o\s+|a\s+|os\s+|as\s+|este\s+)?(?:'
    r'sistema\b|caso\s+de\s+uso\s+(?:é\s+)?(?:finalizado|encerrado)|'
    r'fluxo\s+(?:b[aá]sico\s+|alternativo\s+)?(?:é\s+)?(?:finalizado|encerrado|retorna\b)|'
    r'finaliza\b|fim\s+do\s+caso\b|retorna\b|encerra\b|'
    r'exibe\b|apresenta\b|valida\b|identifica\b|verifica\b|grava\b|limpa\b|'
    r'atualiza\b|abre\b|baixa\b|consiste\b|emite\b|exclui\b|inclui\b|altera\b|'
    r'habilita\b|desabilita\b|carrega\b|envia\b|recebe\b|calcula\b|gera\b|'
    r'registra\b|salva\b|redireciona\b|mostra\b|lista\b'
    r')',
    re.I,
)


def _domain_phrase(text: str, max_words: int = 10) -> str:
    """Extracts a concise domain phrase from a step without introducing ellipsis."""
    s = _clean_claret_str(text).rstrip('.')
    s = re.sub(r'^(?:o\s+|a\s+)?(?:sistema|usu[aá]rio|analista\s+de\s+sistemas|ator)\s+', '', s, flags=re.I).strip()
    if not s:
        return "a operação solicitada"
    words = s.split()
    if len(words) > max_words:
        s = " ".join(words[:max_words])
    if s and s[0].isupper():
        s = s[0].lower() + s[1:]
    return s

# ------------------------------------------------------------------------------
# Natural Language Parser
# ------------------------------------------------------------------------------
class UCSParser:
    """Parses natural language markdown / text UCS files."""

    @classmethod
    def parse_file(cls, path: Path, system_name: Optional[str] = None) -> Optional[NaturalLanguageUCS]:
        try:
            content = path.read_text(encoding="utf-8")
        except Exception as e:
            logger.error(f"Failed to read {path}: {e}")
            return None

        ucs = NaturalLanguageUCS(path)
        ucs.raw_content = content

        # Detect structured Portuguese/DATASUS table-based UCS first
        if re.search(r'^\|\s*id\s*\|\s*passo\s*\|', content, re.M | re.I) and re.search(
            r'fluxo\s+(?:b[aá]sico|principal)', content, re.I
        ):
            return cls._parse_table_ucs(path, content, system_name=system_name)

        # System name resolution (legacy English Markdown UCS)
        if system_name:
            ucs.system_name = system_name
        elif "itrust" in content.lower():
            ucs.system_name = "iTrust2"
        else:
            ucs.system_name = path.parent.parent.name or "System"

        # Title extraction: # UC<N> <Name>
        title_match = re.search(r'^#\s*(UC\d+)?\s*(.*?)$', content, re.M)
        if title_match:
            raw_id = title_match.group(1) or ""
            raw_title = clean_step_text(title_match.group(2)).strip()
            if not raw_id:
                id_m = re.match(r'(UC\d+)', path.stem, re.I)
                raw_id = id_m.group(1).upper() if id_m else path.stem
            ucs.uc_id = raw_id
            ucs.uc_name = f"{raw_id} {raw_title}".strip() if raw_id and not raw_title.startswith(raw_id) else raw_title
        else:
            ucs.uc_id = path.stem
            ucs.uc_name = path.stem

        # Preconditions
        pre_match = re.search(r'##\s*\d+\.1\s*Preconditions?\s*\n(.*?)(?=\n##|\Z)', content, re.S | re.I)
        if pre_match:
            raw_pre = pre_match.group(1).strip()
            cleaned_pre = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', raw_pre)
            cleaned_pre = clean_step_text(cleaned_pre)
            ucs.precondition = cleaned_pre if cleaned_pre.lower() != "none" else "None"

        # Main Flow
        main_match = re.search(r'##\s*\d+\.2\s*Main Flow:?\s*\n(.*?)(?=\n##|\Z)', content, re.S | re.I)
        if main_match:
            ucs.main_flow_text = main_match.group(1).strip()

        # Sub-flows: [S1], [S2] ...
        sub_match = re.search(r'##\s*\d+\.3\s*Sub-flows:?\s*\n(.*?)(?=\n##|\Z)', content, re.S | re.I)
        if sub_match:
            sub_text = sub_match.group(1)
            items = re.findall(r'(?:^\s*[\*\-]\s*)?\[S(\d+)\]:?\s*(.*?)(?=(?:\n\s*[\*\-]\s*\[S\d+\])|\Z)', sub_text, re.S | re.M)
            for num_str, body in items:
                ucs.sub_flows[num_str] = body.strip()

        # Alternative Flows & Exceptions: [E1], [E2], [A1] ...
        alt_match = re.search(r'##\s*\d+\.4\s*Alternative Flows:?\s*\n(.*?)(?=\n##|\Z)', content, re.S | re.I)
        if alt_match:
            alt_text = alt_match.group(1)
            items = re.findall(r'(?:^\s*[\*\-]\s*)?\[([EA]\d+)\]:?\s*(.*?)(?=(?:\n\s*[\*\-]\s*\[[EA]\d+\])|\Z)', alt_text, re.S | re.M)
            for tag, body in items:
                ucs.alt_flows[tag] = body.strip()

        # Data Format / Rules
        format_match = re.search(r'##\s*\d+\.6\s*Data Format:?\s*\n(.*?)(?=\n##|\Z)', content, re.S | re.I)
        if format_match:
            ucs.data_formats = [l.strip() for l in format_match.group(1).splitlines() if l.strip() and not l.strip().startswith('|--')]

        # Derive postcondition from main flow
        post_match = re.search(r'A success message is displayed[^\.\n]*\.', ucs.main_flow_text, re.I)
        if post_match:
            ucs.postcondition = clean_step_text(post_match.group(0))
        else:
            ucs.postcondition = "System processes request successfully and logs transaction."

        return ucs

    @classmethod
    def _parse_table_ucs(cls, path: Path, content: str, system_name: Optional[str] = None) -> NaturalLanguageUCS:
        """Parses structured Markdown UCS documents containing ID/Passo flow tables."""
        ucs = NaturalLanguageUCS(path)
        ucs.raw_content = content
        ucs.is_table_ucs = True

        # System name resolution
        if system_name:
            ucs.system_name = system_name
        elif "sisreg" in ucs.base_stem.lower() or "sisreg" in content[:1500].lower():
            ucs.system_name = "SISREG"
        elif "cnes" in ucs.base_stem.lower() or "cnes" in content[:1500].lower():
            ucs.system_name = "CNES"
        else:
            ucs.system_name = path.parent.parent.name or "Sistema"

        # Title extraction from first '# ...' heading
        title_match = re.search(r'^#\s+(.+?)$', content, re.M)
        if title_match:
            raw_title = _clean_claret_str(title_match.group(1)).replace('[', '').replace(']', '').strip()
            ucs.uc_name = raw_title
        else:
            ucs.uc_name = ucs.base_stem.replace("_", " ")
        ucs.uc_id = ucs.base_stem

        lines = content.splitlines()

        # Parse Revision History table for doc_date and doc_user
        ucs.doc_date = "06/12/2026"
        ucs.doc_user = "DATASUS"
        i = 0
        while i < len(lines):
            ln = lines[i].strip()
            if ln.startswith('|'):
                hdr = _split_md_row(ln)
                hdr_lower = [c.lower() for c in hdr]
                if any('data' in c for c in hdr_lower) and any('autor' in c or 'vers' in c for c in hdr_lower):
                    data_col = next((idx for idx, c in enumerate(hdr_lower) if 'data' in c), 0)
                    autor_col = next((idx for idx, c in enumerate(hdr_lower) if 'autor' in c), None)
                    j = i + 1
                    last_row = None
                    while j < len(lines) and lines[j].strip().startswith('|'):
                        row_cells = _split_md_row(lines[j])
                        if not _is_md_separator_row(row_cells) and any(c.strip() for c in row_cells):
                            last_row = row_cells
                        j += 1
                    if last_row:
                        d_val = _clean_claret_str(last_row[data_col]) if data_col < len(last_row) else ""
                        if re.search(r'\d{2}/\d{2}/\d{4}', d_val):
                            ucs.doc_date = re.search(r'\d{2}/\d{2}/\d{4}', d_val).group(0)
                        if autor_col is not None and autor_col < len(last_row):
                            a_val = _clean_claret_str(last_row[autor_col])
                            a_val = re.sub(r'^CTIS\s*[–\-]\s*', '', a_val).strip()
                            if a_val:
                                ucs.doc_user = a_val
                    i = j
                    continue
            i += 1

        # Extract sections by level-2 headings (## ...), stopping at next level-2..4 heading
        def extract_section_lines(pattern: str) -> List[str]:
            m = re.search(rf'^##\s+(?:{pattern})\s*$(.*?)(?=^#{{2,4}}\s+|\Z)', content, re.M | re.S | re.I)
            if not m:
                return []
            return [l.strip() for l in m.group(1).splitlines() if l.strip()]

        # Actors
        actor_lines = extract_section_lines(r'ATORES|Atores')
        if actor_lines and actor_lines[0].startswith('|'):
            for ln in actor_lines[1:]:
                if not ln.startswith('|'):
                    continue
                cells = _split_md_row(ln)
                if _is_md_separator_row(cells) or not any(cells):
                    continue
                a_name = _clean_claret_str(cells[0])
                a_desc = _clean_claret_str(cells[1]) if len(cells) > 1 and cells[1] else a_name
                if a_name and a_name.lower() != "system":
                    ucs.actors_declared[_to_ascii_camel_case(a_name)] = a_desc or a_name
        elif actor_lines:
            idx = 0
            while idx < len(actor_lines):
                cand = _clean_claret_str(actor_lines[idx])
                if not cand or cand.lower() in {"não se aplica", "não se aplica."}:
                    idx += 1
                    continue
                # If next line looks like a longer description sentence, pair them
                if idx + 1 < len(actor_lines) and len(actor_lines[idx + 1].split()) > len(cand.split()) and len(cand.split()) <= 4:
                    desc = _clean_claret_str(actor_lines[idx + 1])
                    aid = _to_ascii_camel_case(cand)
                    ucs.actors_declared[aid] = f"{cand} - {desc}" if desc != cand else cand
                    idx += 2
                else:
                    aid = _to_ascii_camel_case(cand)
                    ucs.actors_declared[aid] = cand
                    idx += 1

        # Preconditions
        pre_lines = extract_section_lines(r'PRÉ-CONDIÇÕES?|PRE-CONDICOES?|PRÉ-CONDIÇÃO|PRE-CONDICAO')
        if not pre_lines:
            # Check 2-row table starting with | Pré-Condição |
            pre_tbl = re.search(r'^\|\s*Pr[eé]-Condi[çc][aã]o\s*\|.*?\n\|\s*---.*?\n(\|.*?)$', content, re.M | re.I)
            if pre_tbl:
                cells = [c for c in _split_md_row(pre_tbl.group(1)) if c.strip()]
                pre_lines = cells
        pre_filtered = [
            _clean_claret_str(l) for l in pre_lines
            if not l.startswith('|') and _clean_claret_str(l).lower() not in {"não se aplica", "não se aplica."}
        ]
        ucs.precondition = " ; ".join(pre_filtered) if pre_filtered else "Não se aplica."

        # Postconditions
        post_lines = extract_section_lines(r'PÓS-CONDIÇÕES?|POS-CONDICOES?|PÓS-CONDIÇÃO|POS-CONDICAO')
        post_filtered = [
            _clean_claret_str(l) for l in post_lines
            if not l.startswith('|') and _clean_claret_str(l).lower() not in {"não se aplica", "não se aplica."}
        ]
        ucs.postcondition = " ; ".join(post_filtered) if post_filtered else "Não se aplica."

        # Requirements from Extension / Inclusion points and Gatilhos
        for sec_pat in [r'PONTOS\s+DE\s+EXTENS[ÃA]O', r'PONTOS\s+DE\s+INCLUS[ÃA]O']:
            sec_lines = extract_section_lines(sec_pat)
            cleaned_sec = [
                _clean_claret_str(l) for l in sec_lines
                if not l.startswith('|') and _clean_claret_str(l) and _clean_claret_str(l).lower() not in {"não se aplica", "não se aplica.", "-"}
            ]
            idx = 0
            while idx < len(cleaned_sec):
                cur = cleaned_sec[idx]
                if re.match(r'^P[EI]\d+\b', cur) and idx + 1 < len(cleaned_sec) and not re.match(r'^P[EI]\d+\b', cleaned_sec[idx + 1]):
                    ucs.requirements.append(f"{cur} - {cleaned_sec[idx + 1]}")
                    idx += 2
                else:
                    ucs.requirements.append(cur)
                    idx += 1

        # Flow tables under Fluxo Básico / Fluxos Alternativos / Fluxo(s) de Exceção
        current_section: Optional[str] = None
        pending_title: str = ""
        idx = 0
        while idx < len(lines):
            raw_ln = lines[idx].strip()
            if raw_ln.startswith('## ') and not raw_ln.startswith('### '):
                sec_name = raw_ln[3:].strip().lower()
                if any(k in sec_name for k in ['especificação de tela', 'especificacao de tela', 'campos do caso de uso', 'aprovação do documento']):
                    break
                if re.match(r'^fluxos?\s+(?:b[aá]sicos?|principa(?:l|is))\b', sec_name):
                    current_section = "BASIC"
                elif re.match(r'^fluxos?\s+(?:de\s+)?alternativos?\b', sec_name):
                    current_section = "ALT"
                elif re.match(r'^fluxos?\s+de\s+exce[çc][ãa]o\b', sec_name):
                    current_section = "EXC"
                else:
                    current_section = None
                pending_title = ""
                idx += 1
                continue

            if raw_ln.startswith('### '):
                sub_name = raw_ln[4:].strip().lower()
                if re.match(r'^fluxos?\s+(?:b[aá]sicos?|principa(?:l|is))\b', sub_name):
                    current_section = "BASIC"
                    pending_title = ""
                elif re.match(r'^fluxos?\s+(?:de\s+)?alternativos?\b', sub_name):
                    current_section = "ALT"
                    pending_title = ""
                elif re.match(r'^fluxos?\s+de\s+exce[çc][ãa]o\b', sub_name):
                    current_section = "EXC"
                    pending_title = ""
                elif current_section in {"BASIC", "ALT", "EXC"}:
                    pending_title = _clean_claret_str(raw_ln[4:])
                idx += 1
                continue

            if raw_ln.startswith('#### ') and current_section in {"BASIC", "ALT", "EXC"}:
                raw_t = _clean_claret_str(raw_ln[5:])
                raw_t = re.sub(r'^F[AE]0*\d+\s*[-–:]?\s*', '', raw_t, flags=re.I).strip()
                pending_title = raw_t or _clean_claret_str(raw_ln[5:])
                idx += 1
                continue

            if raw_ln.startswith('|') and current_section in {"BASIC", "ALT", "EXC"}:
                hdr_cells = _split_md_row(raw_ln)
                hdr_lower = [c.lower() for c in hdr_cells]
                if 'passo' in hdr_lower:
                    id_col = hdr_lower.index('id') if 'id' in hdr_lower else None
                    passo_col = hdr_lower.index('passo')
                    fluxos_col = next((k for k, c in enumerate(hdr_lower) if 'fluxo' in c), None)
                    regras_col = next((k for k, c in enumerate(hdr_lower) if 'regra' in c), None)
                    msg_col = next((k for k, c in enumerate(hdr_lower) if 'mensag' in c), None)

                    rows_parsed: List[Tuple[int, str, str, str, str]] = []
                    j = idx + 1
                    row_seq = 1
                    while j < len(lines) and lines[j].strip().startswith('|'):
                        rcells = _split_md_row(lines[j])
                        if _is_md_separator_row(rcells) or not any(c.strip() for c in rcells):
                            j += 1
                            continue
                        raw_passo = rcells[passo_col] if passo_col < len(rcells) else ""
                        passo_clean = _clean_claret_str(raw_passo)
                        passo_clean = re.sub(r'^(?:[PAE]\d+(?:\.\d+)?|\d+)\.\s+', '', passo_clean).strip()
                        if passo_clean:
                            raw_id = rcells[id_col].strip() if id_col is not None and id_col < len(rcells) else ""
                            orig_num = int(raw_id) if raw_id.isdigit() else row_seq
                            flux_val = _clean_claret_str(rcells[fluxos_col]) if fluxos_col is not None and fluxos_col < len(rcells) else ""
                            reg_val = _clean_claret_str(rcells[regras_col]) if regras_col is not None and regras_col < len(rcells) else ""
                            msg_val = _clean_claret_str(rcells[msg_col]) if msg_col is not None and msg_col < len(rcells) else ""
                            rows_parsed.append((orig_num, passo_clean, flux_val, reg_val, msg_val))
                            row_seq += 1
                        j += 1

                    if current_section == "BASIC":
                        ucs.basic_rows.extend(rows_parsed)
                    elif current_section == "ALT":
                        flow_title = pending_title or f"Fluxo Alternativo {len(ucs.alt_tables) + 1}"
                        ucs.alt_tables.append((flow_title, rows_parsed))
                    elif current_section == "EXC":
                        flow_title = pending_title or f"Fluxo de Exceção {len(ucs.exc_tables) + 1}"
                        ucs.exc_tables.append((flow_title, rows_parsed))

                    pending_title = ""
                    idx = j
                    continue

            idx += 1

        return ucs

# ------------------------------------------------------------------------------
# CLARET Generator & Alternation Enforcer
# ------------------------------------------------------------------------------
class ClaretModelGenerator:
    """Generates strictly valid .claret specification from NaturalLanguageUCS."""

    def __init__(self, ucs: NaturalLanguageUCS, version: str = "1.0", author: str = "Admin"):
        self.ucs = ucs
        self.version = version
        self.author = author
        self.actors: Dict[str, str] = {}
        self.basic_steps: List[ParsedStep] = []
        self.alternatives: List[ParsedFlow] = []
        self.exceptions: List[ParsedFlow] = []

    def build_specification(self) -> str:
        """Constructs the complete .claret DSL text conforming strictly to CLARET grammar."""
        self._build_flows()
        self._ensure_golden_rule()

        lines: List[str] = []
        lines.append(f'systemName "{self.ucs.system_name}"')
        lines.append(f'usecase "{self.ucs.uc_name}" {{')
        lines.append(f'  version "{self.version}" type "Creation" user "{self.author}" date "30/10/2026"')

        # Actor declarations (excluding system)
        for actor_id, actor_desc in sorted(self.actors.items()):
            if actor_id.lower() != "system":
                lines.append(f'  actor {actor_id} "{actor_desc}"')

        # Precondition
        pre = self.ucs.precondition or "There is an active authenticated session."
        lines.append(f'  preCondition "{pre}"')

        # Basic Flow
        lines.append('  basic {')
        for i, st in enumerate(self.basic_steps, start=1):
            extras: List[str] = []
            if st.af_refs:
                extras.append(f"af[{', '.join(str(x) for x in st.af_refs)}]")
            if st.ef_refs:
                extras.append(f"ef[{', '.join(str(x) for x in st.ef_refs)}]")
            extra_str = f" {' '.join(extras)}" if extras else ""
            lines.append(f'    step {i} {st.actor} "{st.action}"{extra_str}')
        lines.append('  }')

        # Alternative Flows
        for af in self.alternatives:
            lines.append(f'  alternative {af.flow_id} "{af.title}" {{')
            for j, st in enumerate(af.steps, start=1):
                bs_str = f" bs {st.bs_ref}" if st.bs_ref is not None else ""
                lines.append(f'    step {j} {st.actor} "{st.action}"{bs_str}')
            lines.append('  }')

        # Exception Flows
        for ef in self.exceptions:
            lines.append(f'  exception {ef.flow_id} "{ef.title}" {{')
            for j, st in enumerate(ef.steps, start=1):
                lines.append(f'    step {j} {st.actor} "{st.action}"')
            lines.append('  }')

        # Postcondition
        post = self.ucs.postcondition or "System completed execution."
        lines.append(f'  postCondition "{post}"')
        lines.append('}')

        return "\n".join(lines) + "\n"

    def _split_into_sentences(self, text: str) -> List[str]:
        """Splits narrative into sentences while strictly preserving full text."""
        cleaned = re.sub(r'^\s*[\*\-]\s+', '', text, flags=re.M)
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])', cleaned) if s.strip()]
        if not sentences and cleaned.strip():
            sentences = [cleaned.strip()]
        return sentences

    def _build_flows(self):
        """Processes subflows, alternative flows, and exception rules."""
        # 1. Primary Flow (S1 or Main Flow)
        primary_text = self.ucs.sub_flows.get("1", self.ucs.main_flow_text)
        sentences = self._split_into_sentences(primary_text)

        actor_key, actor_desc = identify_actor(primary_text)
        self.actors[actor_key] = actor_desc

        actor_action_parts: List[str] = []
        system_response_parts: List[str] = []

        for s in sentences:
            s_clean = clean_step_text(s)
            if not s_clean:
                continue
            lower_s = s_clean.lower()
            if any(k in lower_s for k in ["system prompts", "a message", "message shows", "displays", "confirms", "action is logged", "success message"]):
                system_response_parts.append(s_clean)
            else:
                actor_action_parts.append(s_clean)

        actor_action = " ".join(actor_action_parts) if actor_action_parts else clean_step_text(sentences[0])
        system_response = " ".join(system_response_parts) if system_response_parts else "displays a success message and logs transaction"

        # Basic step 1: Actor action
        step1 = ParsedStep(actor=actor_key, action=actor_action)
        # Basic step 2: System response
        step2 = ParsedStep(actor="system", action=system_response)

        self.basic_steps = [step1, step2]

        # 2. Process Exception Flows [E1], [E2] ...
        ef_id = 1
        ef_list: List[int] = []
        for tag, text in sorted(self.ucs.alt_flows.items()):
            if tag.startswith("E") or "error" in text.lower() or "prompt" in text.lower() or "fail" in text.lower() or "must match" in text.lower():
                clean_exc = clean_step_text(text)
                title = self._derive_exception_title(clean_exc, f"Exception {ef_id}")
                ef_flow = ParsedFlow(flow_id=ef_id, title=title)

                # Exception step 1 must be system action
                if clean_exc.lower().startswith("the system"):
                    exc_action = re.sub(r'^(?:the\s+)?system\s+', '', clean_exc, flags=re.I).strip()
                elif clean_exc.lower().startswith("the user") or clean_exc.lower().startswith("an admin"):
                    exc_action = f"alerts that {clean_exc}"
                else:
                    exc_action = f"prompts that {clean_exc}"

                ef_flow.steps.append(ParsedStep(actor="system", action=exc_action))
                self.exceptions.append(ef_flow)
                ef_list.append(ef_id)
                ef_id += 1

        # Link exception references to basic system step (step 2)
        if ef_list:
            self.basic_steps[1].ef_refs = ef_list

        # 3. Process Alternative Flows from other subflows [S2], [S3] ...
        af_id = 1
        af_list: List[int] = []
        for sub_id, text in sorted(self.ucs.sub_flows.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 99):
            if sub_id == "1":
                continue  # S1 is primary
            
            sub_actor_key, sub_actor_desc = identify_actor(text, default_actor=actor_key)
            self.actors[sub_actor_key] = sub_actor_desc

            sub_sentences = self._split_into_sentences(text)
            sub_actor_parts: List[str] = []
            for s in sub_sentences:
                s_clean = clean_step_text(s)
                if not s_clean:
                    continue
                lower_s = s_clean.lower()
                if not any(k in lower_s for k in ["a message", "message shows", "confirms action"]):
                    sub_actor_parts.append(s_clean)

            af_action = " ".join(sub_actor_parts) if sub_actor_parts else clean_step_text(sub_sentences[0])
            title = self._derive_alternative_title(af_action, f"Alternative {af_id}")
            af_flow = ParsedFlow(flow_id=af_id, title=title)

            # Step 1 in alternative flow: Actor action returning to basic step 2 (system confirmation)
            af_step = ParsedStep(actor=sub_actor_key, action=af_action, bs_ref=2)
            af_flow.steps.append(af_step)

            self.alternatives.append(af_flow)
            af_list.append(af_id)
            af_id += 1

        # Link alternative references to basic actor step (step 1)
        if af_list:
            self.basic_steps[0].af_refs = af_list

    def _derive_exception_title(self, text: str, fallback: str) -> str:
        """Derives a concise, highly contextual title for an exception flow without ellipsis."""
        clean = clean_step_text(text)
        lower = clean.lower()

        # Specific domain and semantic checks
        if "identical to" in lower and "current password" in lower:
            return "New password identical to current password"
        if "repeated password must match" in lower or "two different values" in lower or "password mismatch" in lower or ("password" in lower and "match" in lower):
            return "Password confirmation mismatch"
        if "temporary password has expired" in lower or "password has expired" in lower:
            return "Temporary password expired"
        if "no valid email" in lower or "no email" in lower or "unable to reset this account" in lower:
            return "No valid email associated with account"
        if "unrecognized username" in lower or "no user found" in lower:
            return "User not found"
        if "unsaved changes" in lower:
            return "Unsaved changes warning"
        if "banned" in lower:
            return "User or IP address banned"
        if "lock out" in lower or "locked out" in lower:
            return "Account lockout after failed attempts"
        if "data format" in lower or "correct the format" in lower or "conform to appropriate data format" in lower:
            return "Invalid data field format"
        if "incorrect or invalid" in lower or "fields that are incorrect" in lower or "enters invalid data" in lower or "invalid data" in lower:
            return "Invalid data entered"
        if "upload fails" in lower or "file is rejected" in lower or "failed to upload" in lower:
            return "File upload failure"
        if "no current or past" in lower or "no data is in the system" in lower or "cannot be calculated without" in lower or "data has not been uploaded" in lower:
            return "No records or data available"
        if "inactivity" in lower or ("session" in lower and "terminate" in lower):
            return "Session timeout due to inactivity"

        # Quoted message check
        quoted = re.search(r"['\"]([^'\"]{4,40})['\"]", clean)
        if quoted and any(w in quoted.group(1).lower() for w in ["must", "error", "invalid", "unable", "not found", "failed", "cannot", "expired"]):
            return quoted.group(1).capitalize().rstrip(".")

        # Structural extraction
        s = clean.split('.')[0].strip()
        s = s.split(' because ')[0].strip()
        s = re.sub(r'^(?:if\s+)?(?:(?:the|an?)\s+)?(?:user|admin|patient|hcp)\s+attempts\s+to\s+', '', s, flags=re.I)
        s = re.sub(r'^(?:if\s+)?(?:(?:the|an?)\s+)?(?:user|admin|patient|hcp)\s+is\s+attempting\s+to\s+', '', s, flags=re.I)
        s = re.sub(r'^(?:if\s+)?(?:(?:the|an?)\s+)?(?:user|admin|patient|hcp)\s+', '', s, flags=re.I)
        s = re.sub(r'^(?:an\s+)?error\s+(?:message\s+)?(?:is\s+displayed|appears|is\s+thrown)(?:\s+(?:stating|saying|describing))?\s*', '', s, flags=re.I)
        s = re.sub(r'^(?:the\s+)?system\s+prompts\s+(?:the\s+)?(?:user|admin|patient|hcp)\s+to\s+', '', s, flags=re.I)
        s = re.sub(r'\s+or\s+(?:an\s+)?error\s+is\s+(?:displayed|shown).*$', '', s, flags=re.I)

        words = s.split()
        if len(words) > 7:
            s = ' '.join(words[:6])
        s = s.strip(' ,;:-')
        return s.capitalize() if len(s) > 3 else fallback

    def _derive_alternative_title(self, text: str, fallback: str) -> str:
        """Derives a concise, highly contextual title for an alternative flow without ellipsis."""
        clean = clean_step_text(text)
        lower = clean.lower()

        # Delete confirmation / deletion action
        del_match = re.search(r'(?:confirms\s+the\s+delete.*?delete\s+(?:the\s+)?(\w+)|to\s+delete\s+(?:the\s+)?(\w+))', clean, re.I)
        if del_match:
            obj = del_match.group(1) or del_match.group(2)
            return f"Delete {obj.lower()}"

        # Button presses
        btn_match = re.search(r'press(?:es)?\s+(?:the\s+)?(?:button\s+to\s+)?(add|delete|save|edit|update|submit|cancel|remove)\s+(?:the\s+)?(\w+)', clean, re.I)
        if btn_match:
            act, obj = btn_match.group(1), btn_match.group(2)
            if obj.lower() != "button":
                return f"{act.capitalize()} {obj.lower()}"

        # Option selection
        opt_action = re.search(r'selects\s+(?:an?\s+option\s+to\s+)?(add|create|delete|edit|view|modify|update|remove)\s+(?:a|an|the)?\s*([a-zA-Z0-9\s_-]+?)(?:\.|\s+and|\s+button|$)', clean, re.I)
        if opt_action:
            act, obj = opt_action.group(1), opt_action.group(2).strip()
            words = obj.split()
            if len(words) > 3:
                obj = " ".join(words[:3])
            return f"{act.capitalize()} {obj.lower()}"

        # Selects existing to action
        obj_action = re.search(r'selects\s+(?:an?\s+)?existing\s+(\w+)\s+to\s+(\w+)', clean, re.I)
        if obj_action:
            obj, act = obj_action.group(1), obj_action.group(2)
            return f"{act.capitalize()} existing {obj.lower()}"

        # View actions
        view_match = re.search(r'selects\s+to\s+view\s+(?:their\s+)?(\w+(?:\s+\w+)?)', clean, re.I)
        if view_match:
            return f"View {view_match.group(1).lower()}"

        if "reset their password" in lower or "reset password" in lower:
            return "Reset password"

        # Data entry actions
        enter_match = re.search(r'(?:enters|provides|records|modifies|updates|submits)\s+(?:the\s+)?([a-zA-Z0-9\s_-]+?)(?:\s+(?:in|for|of|from|that)|\.|$)', clean, re.I)
        if enter_match:
            verb = re.search(r'(enters|provides|records|modifies|updates|submits)', clean, re.I).group(1)
            obj = enter_match.group(1).strip()
            words = obj.split()
            if len(words) > 4:
                obj = " ".join(words[:3])
            v_map = {"enters": "Enter", "provides": "Provide", "records": "Record", "modifies": "Modify", "updates": "Update", "submits": "Submit"}
            v_title = v_map.get(verb.lower(), verb.capitalize())
            return f"{v_title} {obj.lower()}"

        # Condition checks
        if_match = re.search(r'if\s+(?:the\s+)?patient\s+is\s+([^,.]+)', clean, re.I)
        if if_match:
            cond = if_match.group(1).strip()
            return f"Patient is {cond.lower()}"

        sel_match = re.search(r'selected\s+for\s+([^,.]+)', clean, re.I)
        if sel_match:
            field = sel_match.group(1).strip()
            return f"Select {field.lower()}"

        # Clean fallback
        first_clause = clean.split('.')[0].strip()
        first_clause = first_clause.split(' because ')[0].strip()
        first_clause = re.sub(r'^(?:(?:the|an?)\s+)?(?:admin|administrator|user|patient|hcp|doctor)\s+', '', first_clause, flags=re.I)
        words = first_clause.split()
        if len(words) > 6:
            first_clause = ' '.join(words[:5])
        first_clause = first_clause.strip(' ,;:-')
        return first_clause.capitalize() if len(first_clause) > 3 else fallback

    def _ensure_golden_rule(self):
        """Verifies and strictly enforces Golden Rule alternation across all flows."""
        # Basic Flow
        for i in range(len(self.basic_steps) - 1):
            curr_act = self.basic_steps[i].actor.lower()
            next_act = self.basic_steps[i + 1].actor.lower()
            if (curr_act == "system" and next_act == "system") or (curr_act != "system" and next_act != "system"):
                if curr_act != "system":
                    self.basic_steps.insert(i + 1, ParsedStep(actor="system", action="processes step and presents form"))
                else:
                    self.basic_steps.insert(i + 1, ParsedStep(actor=list(self.actors.keys())[0], action="confirms action"))

        # Alternative Flows must start with actor
        for af in self.alternatives:
            if af.steps and af.steps[0].actor.lower() == "system":
                af.steps[0].actor = list(self.actors.keys())[0]

        # Exception Flows must start with system
        for ef in self.exceptions:
            if ef.steps and ef.steps[0].actor.lower() != "system":
                ef.steps[0].actor = "system"


class TableClaretGenerator:
    """
    Generates strictly valid .claret specification from structured table NaturalLanguageUCS,
    enforcing 1-to-1 verbatim step preservation, reflexive Golden Rule alternation,
    requirements clauses, and strict af/ef/bs parity.
    """

    def __init__(self, ucs: NaturalLanguageUCS, version: str = "1.0", flow_type: str = "Creation"):
        self.ucs = ucs
        self.version = version
        self.flow_type = flow_type
        self.actors: Dict[str, str] = dict(ucs.actors_declared)
        self.primary_actor: str = next(iter(self.actors.keys()), "usuario")
        if self.primary_actor not in self.actors:
            self.actors[self.primary_actor] = "Usuário"
        self.basic_steps: List[ParsedStep] = []
        self.alternatives: List[ParsedFlow] = []
        self.exceptions: List[ParsedFlow] = []

    def _classify_party(self, text: str) -> str:
        """Determines whether a verbatim Portuguese step is executed by 'system' or an actorId."""
        stripped = text.strip()
        if _SYSTEM_STEP_PREFIX_RE.match(stripped):
            return "system"
        low = stripped.lower()
        # Handle trigger / conditional lead-ins ("O Caso de uso inicia...", "No passo...", "Quando...")
        if re.match(r'^(?:(?:o|este)\s+(?:caso\s+de\s+uso|fluxo)\s+(?:é\s+iniciado|inicia|tem\s+in[íi]cio)|nos?\s+passos?\b|quando\b)', low):
            action_clause = low.split(';', 1)[1].strip() if ';' in low else low
            if re.search(r'\bo\s+sistema\b|\bsistema\s+(?:exibe|apresenta|valida|verifica|retorna|grava|identifica|inclui|atualiza)', action_clause):
                return "system"
            if re.search(r'\bo\s+ator\b|\bator\b', action_clause):
                if len(self.ucs.actors_declared) > 1:
                    self.actors.setdefault("ator", "Ator")
                    return "ator"
                return self.primary_actor
            return "system"
        if re.match(r'^(?:o\s+)?analista\s+de\s+sistemas\b', low):
            aid = "analistaDeSistemas"
            self.actors.setdefault(aid, "Analista de Sistemas")
            return aid
        if re.match(r'^(?:o\s+)?usu[aá]rio\b', low):
            aid = "usuario"
            self.actors.setdefault(aid, "Usuário")
            return aid
        if re.match(r'^(?:o\s+)?ator\b', low) and len(self.ucs.actors_declared) > 1:
            self.actors.setdefault("ator", "Ator")
            return "ator"
        return self.primary_actor

    def _build_alternating_steps(
        self,
        raw_rows: List[Tuple[int, str, str, str, str]],
        must_start_with: str,
        must_end_with: Optional[str] = None,
        flow_context: str = "basic",
        title: str = "",
    ) -> Tuple[List[ParsedStep], Dict[int, int]]:
        """
        Builds strictly alternating steps preserving 100% of original rows verbatim 1-to-1,
        inserting reflexive intermediate steps of the opposite party where needed.
        Returns (steps, orig_num_to_1based_new_step).
        """
        steps: List[ParsedStep] = []
        orig_to_new: Dict[int, int] = {}

        if not raw_rows:
            if must_start_with == "system":
                steps.append(ParsedStep(actor="system", action=f"verifica a condição de exceção: {title or 'erro'}"))
            else:
                steps.append(ParsedStep(actor=self.primary_actor, action=f"aciona a funcionalidade {title or self.ucs.uc_name}"))
                if must_end_with == "system":
                    steps.append(ParsedStep(actor="system", action="processa a solicitação e conclui o fluxo"))
            return steps, orig_to_new

        for idx, (orig_num, passo_text, _flux, _reg, _msg) in enumerate(raw_rows):
            party = self._classify_party(passo_text)

            if not steps:
                # Enforce starting party
                if must_start_with == "actor" and party == "system":
                    if flow_context == "basic":
                        refl = f"acessa a funcionalidade e solicita que o sistema {_domain_phrase(passo_text)}"
                    else:
                        refl = f"seleciona e aciona a opção {title or 'do fluxo alternativo'}"
                    steps.append(ParsedStep(actor=self.primary_actor, action=refl))
                elif must_start_with == "system" and party != "system":
                    refl = f"verifica a condição de exceção: {title or _domain_phrase(passo_text)}"
                    steps.append(ParsedStep(actor="system", action=refl))
            else:
                prev_party = steps[-1].actor
                prev_is_sys = prev_party == "system"
                curr_is_sys = party == "system"
                if prev_is_sys == curr_is_sys:
                    if prev_is_sys:
                        # system -> system: insert reflexive actor step
                        low_next = passo_text.lower()
                        if any(k in low_next for k in ["finaliza", "caso de uso é finalizado", "fim do caso"]):
                            refl = "conclui a visualização e aguarda a finalização do caso de uso"
                        elif "retorna" in low_next:
                            refl = "toma ciência da informação exibida e aguarda o retorno ao fluxo chamador"
                        elif "exibe mensagem" in low_next or "apresenta mensagem" in low_next:
                            refl = "aguarda a exibição da mensagem pelo sistema"
                        else:
                            refl = f"acompanha e prossegue enquanto o sistema {_domain_phrase(passo_text)}"
                        steps.append(ParsedStep(actor=self.primary_actor, action=refl))
                    else:
                        # actor -> actor: insert reflexive system step
                        refl = f"registra a ação anterior e disponibiliza a tela enquanto o usuário {_domain_phrase(passo_text)}"
                        steps.append(ParsedStep(actor="system", action=refl))

            steps.append(ParsedStep(actor=party, action=passo_text))
            orig_to_new[orig_num] = len(steps)

        if must_end_with == "system" and steps[-1].actor != "system":
            if flow_context == "exception":
                steps.append(ParsedStep(actor="system", action="encerra o tratamento da exceção"))
            else:
                steps.append(ParsedStep(actor="system", action="processa a solicitação e conclui o fluxo"))

        return steps, orig_to_new

    def build_specification(self) -> str:
        """Builds the full .claret DSL specification conforming to CLARET grammar and Golden Rule."""
        # 1. Basic Flow (must start with actor, end with system)
        self.basic_steps, orig_to_new = self._build_alternating_steps(
            self.ucs.basic_rows,
            must_start_with="actor",
            must_end_with="system",
            flow_context="basic",
            title=self.ucs.uc_name,
        )

        # 2. Alternative Flows (must start with actor)
        for idx, (af_title, af_rows) in enumerate(self.ucs.alt_tables, start=1):
            af_flow = ParsedFlow(flow_id=idx, title=af_title)
            af_steps, _ = self._build_alternating_steps(
                af_rows,
                must_start_with="actor",
                must_end_with=None,
                flow_context="alternative",
                title=af_title,
            )
            # Check for return to basic flow in last original step
            if af_rows and af_steps:
                last_orig_text = af_rows[-1][1]
                ret_m = re.search(
                    r'retorna\s+(?:ao\s+|para\s+o\s+)?passo\s+(?:(\d+)\b.*?(?:fluxo\s+b[aá]sico|fb)|fb\.?\s*(\d+)\b)',
                    last_orig_text,
                    re.I,
                )
                if ret_m:
                    orig_ret = int(ret_m.group(1) or ret_m.group(2))
                    target_bs = orig_to_new.get(orig_ret)
                    if target_bs is None and self.basic_steps:
                        target_bs = min(max(1, orig_ret), len(self.basic_steps))
                    if target_bs is not None and self.basic_steps:
                        last_is_sys = af_steps[-1].actor == "system"
                        target_is_sys = self.basic_steps[target_bs - 1].actor == "system"
                        if last_is_sys == target_is_sys:
                            if target_bs + 1 <= len(self.basic_steps):
                                target_bs += 1
                            elif target_bs - 1 >= 1:
                                target_bs -= 1
                        af_steps[-1].bs_ref = target_bs
            af_flow.steps = af_steps
            self.alternatives.append(af_flow)

        # 3. Exception Flows (must start with system, end with system)
        for idx, (ef_title, ef_rows) in enumerate(self.ucs.exc_tables, start=1):
            ef_flow = ParsedFlow(flow_id=idx, title=ef_title)
            ef_flow.steps, _ = self._build_alternating_steps(
                ef_rows,
                must_start_with="system",
                must_end_with="system",
                flow_context="exception",
                title=ef_title,
            )
            self.exceptions.append(ef_flow)

        # 4. Wire af[...] to actor steps and ef[...] to system steps in basic flow
        actor_indices = [i for i, st in enumerate(self.basic_steps) if st.actor != "system"]
        system_indices = [i for i, st in enumerate(self.basic_steps) if st.actor == "system"]

        attached_afs: Set[int] = set()
        attached_efs: Set[int] = set()

        for orig_num, _passo, flux_col, _reg, _msg in self.ucs.basic_rows:
            if not flux_col or orig_num not in orig_to_new:
                continue
            b_idx = orig_to_new[orig_num] - 1

            for m in re.finditer(r'\bFA0*(\d+)\b', flux_col, re.I):
                fa_id = int(m.group(1))
                if 1 <= fa_id <= len(self.alternatives) and actor_indices:
                    target_idx = b_idx
                    if self.basic_steps[target_idx].actor == "system":
                        next_actors = [i for i in actor_indices if i > b_idx]
                        prev_actors = [i for i in actor_indices if i < b_idx]
                        target_idx = next_actors[0] if next_actors else prev_actors[-1]
                    if fa_id not in self.basic_steps[target_idx].af_refs:
                        self.basic_steps[target_idx].af_refs.append(fa_id)
                    attached_afs.add(fa_id)

            for m in re.finditer(r'\bFE0*(\d+)\b', flux_col, re.I):
                fe_id = int(m.group(1))
                if 1 <= fe_id <= len(self.exceptions) and system_indices:
                    target_idx = b_idx
                    if self.basic_steps[target_idx].actor != "system":
                        next_sys = [i for i in system_indices if i > b_idx]
                        prev_sys = [i for i in system_indices if i < b_idx]
                        target_idx = next_sys[0] if next_sys else prev_sys[-1]
                    if fe_id not in self.basic_steps[target_idx].ef_refs:
                        self.basic_steps[target_idx].ef_refs.append(fe_id)
                    attached_efs.add(fe_id)

        # Ensure every declared FA / FE (even those chained from other FAs) is reachable from basic flow
        unattached_afs = [af.flow_id for af in self.alternatives if af.flow_id not in attached_afs]
        if unattached_afs and actor_indices:
            with_af = [i for i in actor_indices if self.basic_steps[i].af_refs]
            non_term_actors = [i for i in actor_indices if "finaliza" not in self.basic_steps[i].action.lower()]
            default_af_idx = with_af[0] if with_af else (non_term_actors[-1] if non_term_actors else actor_indices[0])
            for fa_id in unattached_afs:
                if fa_id not in self.basic_steps[default_af_idx].af_refs:
                    self.basic_steps[default_af_idx].af_refs.append(fa_id)

        unattached_efs = [ef.flow_id for ef in self.exceptions if ef.flow_id not in attached_efs]
        if unattached_efs and system_indices:
            with_ef = [i for i in system_indices if self.basic_steps[i].ef_refs]
            non_term_sys = [i for i in system_indices if "finaliza" not in self.basic_steps[i].action.lower()]
            default_ef_idx = with_ef[0] if with_ef else (non_term_sys[-1] if non_term_sys else system_indices[0])
            for fe_id in unattached_efs:
                if fe_id not in self.basic_steps[default_ef_idx].ef_refs:
                    self.basic_steps[default_ef_idx].ef_refs.append(fe_id)

        for st in self.basic_steps:
            st.af_refs.sort()
            st.ef_refs.sort()

        # 5. Render CLARET syntax
        lines: List[str] = []
        lines.append(f'systemName "{self.ucs.system_name}"')
        lines.append(f'usecase "{self.ucs.uc_name}" {{')
        lines.append(f'  version "{self.version}" type "{self.flow_type}" user "{self.ucs.doc_user}" date "{self.ucs.doc_date}"')

        for req in self.ucs.requirements:
            lines.append(f'  requirements "{_clean_claret_str(req)}"')

        # Declare all non-system actors actually used or declared
        used_actors = {st.actor for st in self.basic_steps if st.actor != "system"}
        for af in self.alternatives:
            used_actors.update(st.actor for st in af.steps if st.actor != "system")
        for ef in self.exceptions:
            used_actors.update(st.actor for st in ef.steps if st.actor != "system")
        for aid in sorted(set(self.actors.keys()) | used_actors):
            if aid.lower() != "system":
                lines.append(f'  actor {aid} "{self.actors.get(aid, aid)}"')

        lines.append(f'  preCondition "{self.ucs.precondition or "Não se aplica."}"')

        lines.append('  basic {')
        for i, st in enumerate(self.basic_steps, start=1):
            extras: List[str] = []
            if st.af_refs:
                extras.append(f"af[{', '.join(str(x) for x in st.af_refs)}]")
            if st.ef_refs:
                extras.append(f"ef[{', '.join(str(x) for x in st.ef_refs)}]")
            extra_str = f" {' '.join(extras)}" if extras else ""
            lines.append(f'    step {i} {st.actor} "{st.action}"{extra_str}')
        lines.append('  }')

        for af in self.alternatives:
            lines.append(f'  alternative {af.flow_id} "{af.title}" {{')
            for j, st in enumerate(af.steps, start=1):
                bs_str = f" bs {st.bs_ref}" if st.bs_ref is not None else ""
                lines.append(f'    step {j} {st.actor} "{st.action}"{bs_str}')
            lines.append('  }')

        for ef in self.exceptions:
            lines.append(f'  exception {ef.flow_id} "{ef.title}" {{')
            for j, st in enumerate(ef.steps, start=1):
                lines.append(f'    step {j} {st.actor} "{st.action}"')
            lines.append('  }')

        lines.append(f'  postCondition "{self.ucs.postcondition or "Não se aplica."}"')
        lines.append('}')

        return "\n".join(lines) + "\n"

# ------------------------------------------------------------------------------
# Batch Translator Orchestrator
# ------------------------------------------------------------------------------
class UCSToClaretTranslator:
    """Discovers, parses, translates, and writes .claret files."""

    def __init__(self, dirs: List[Path], output_dir: Path, system_name: Optional[str] = None, version: str = "1.0"):
        self.dirs = [d.resolve() for d in dirs]
        self.output_dir = output_dir.resolve()
        self.system_name = system_name
        self.version = version
        self.validation_ok: bool = True

    def discover_ucs_files(self) -> List[Path]:
        """Discovers all markdown/text UCS files across the specified directories."""
        discovered: List[Path] = []
        for d in self.dirs:
            if d.is_file():
                if self._is_ucs_file(d):
                    discovered.append(d)
            elif d.is_dir():
                for root, _, files in os.walk(d):
                    for f in files:
                        p = Path(root) / f
                        if self._is_ucs_file(p):
                            discovered.append(p)
        return sorted(list(set(discovered)))

    def _is_ucs_file(self, p: Path) -> bool:
        """Determines if a given file is a Use Case Specification."""
        if p.suffix.lower() not in [".md", ".txt"]:
            return False
        name_lower = p.stem.lower()
        if name_lower in ["readme", "architecture", "developers-guide", "home", "requirements"]:
            return False
        if re.match(r'^(uc\d+|euc_?\d+|cdu|usecase|use_case|cnes_|sisreg)', name_lower):
            return True
        try:
            head = p.read_text(encoding="utf-8", errors="replace")[:2500]
            if any(marker in head for marker in [
                "# UC", "Main Flow", "Preconditions",
                "Fluxo Básico", "Fluxo Basico", "FLUXOS DE EVENTOS",
                "FLUXOS de EVENTOS", "Especificação de Caso de Uso", "Pré-Condiç"
            ]):
                return True
        except Exception:
            pass
        return False

    def _extract_version_subfolder(self, p: Path, has_revision_suffixes: bool = False) -> Optional[str]:
        """Identifies version folder for p (e.g. 'v1', 'v2') from ancestor dirs or Windows copy suffixes."""
        for part in reversed(p.parent.parts):
            if re.match(r'^v\d+(\.\d+)?$', part, re.I):
                return part.lower()
        for bd in self.dirs:
            try:
                rel = p.relative_to(bd)
                if re.match(r'^v\d+(\.\d+)?$', bd.name, re.I):
                    return bd.name.lower()
                if rel.parts and re.match(r'^v\d+(\.\d+)?$', rel.parts[0], re.I):
                    return rel.parts[0].lower()
            except ValueError:
                pass
        if has_revision_suffixes:
            m = re.search(r'\((\d+)\)\s*$', p.stem)
            rev_num = int(m.group(1)) + 1 if m else 1
            return f"v{rev_num}"
        return None

    @staticmethod
    def _version_sort_key(ver_sub: Optional[str]) -> Tuple[int, float, str]:
        if not ver_sub:
            return (0, 0.0, "")
        m = re.search(r'(\d+(?:\.\d+)?)', ver_sub)
        return (1, float(m.group(1)) if m else 0.0, ver_sub)

    def translate_all(
        self,
        validate: bool = True,
        no_convert: bool = False,
        overwrite_md: bool = False,
    ) -> List[Path]:
        """Converts non-Markdown docs in-place to .md, then translates all UCS files into versioned claret_src/."""
        if not no_convert:
            converted_mds = convert_documents_in_dirs(self.dirs, overwrite=overwrite_md)
            if converted_mds:
                logger.info(f"Pre-converted {len(converted_mds)} document(s) to Markdown (.md).")

        files = self.discover_ucs_files()
        logger.info(f"Discovered {len(files)} UCS files across {len(self.dirs)} directories.")

        has_revision_suffixes = any(re.search(r'\(\d+\)\s*$', f.stem) for f in files)
        file_plan: List[Tuple[Path, Optional[str], str]] = []
        for p in files:
            ver_sub = self._extract_version_subfolder(p, has_revision_suffixes=has_revision_suffixes)
            base_stem = re.sub(r'\s*\(\d+\)\s*$', '', p.stem).strip()
            file_plan.append((p, ver_sub, base_stem))

        file_plan.sort(key=lambda item: (self._version_sort_key(item[1]), item[2].replace('-', '~'), item[0].name))

        self.output_dir.mkdir(parents=True, exist_ok=True)
        translated_paths: List[Path] = []
        claret_hash_cache: Dict[Tuple[str, str], Tuple[str, str]] = {}

        for p, ver_sub, base_stem in file_plan:
            logger.info(f"Processing UCS: {p}")
            if ver_sub:
                target_dir = self.output_dir / ver_sub
                target_dir.mkdir(parents=True, exist_ok=True)
                if self.version == "1.0":
                    v_match = re.search(r'\d+(\.\d+)?', ver_sub)
                    ver_str = f"{v_match.group(0)}.0" if v_match and "." not in v_match.group(0) else (v_match.group(0) if v_match else self.version)
                else:
                    ver_str = self.version
            else:
                target_dir = self.output_dir
                ver_str = self.version

            md_hash = hashlib.sha256(p.read_bytes()).hexdigest()
            cache_key = (base_stem, md_hash)

            if cache_key in claret_hash_cache:
                pascal_name, cached_claret = claret_hash_cache[cache_key]
                flow_type = "Creation" if ver_str == "1.0" else "Modification"
                claret_content = re.sub(
                    r'(^\s*version\s+)"[^"]+"(\s+type\s+)"[^"]+"',
                    rf'\1"{ver_str}"\2"{flow_type}"',
                    cached_claret,
                    count=1,
                    flags=re.M,
                )
                logger.info(f"  -> Reused cached CLARET ({md_hash[:8]}) for {ver_sub or 'root'}/{pascal_name}")
            else:
                parsed_ucs = UCSParser.parse_file(p, system_name=self.system_name)
                if not parsed_ucs:
                    continue

                if parsed_ucs.is_table_ucs:
                    flow_type = "Creation" if ver_str == "1.0" else "Modification"
                    generator = TableClaretGenerator(parsed_ucs, version=ver_str, flow_type=flow_type)
                    claret_content = generator.build_specification()
                    raw_target_name = parsed_ucs.base_stem
                else:
                    generator = ClaretModelGenerator(parsed_ucs, version=ver_str)
                    claret_content = generator.build_specification()
                    raw_target_name = f"{parsed_ucs.uc_id}_{parsed_ucs.uc_name.replace(parsed_ucs.uc_id, '').strip()}"

                pascal_name = to_pascal_case_with_acronyms(raw_target_name)
                if not pascal_name.endswith(".claret"):
                    pascal_name += ".claret"
                claret_hash_cache[cache_key] = (pascal_name, claret_content)

            out_file = target_dir / pascal_name
            out_file.write_text(claret_content, encoding="utf-8")
            logger.info(f"  -> Generated: {out_file.relative_to(self.output_dir)}")
            translated_paths.append(out_file)

        self.validation_ok = True
        if validate and translated_paths:
            self.validation_ok = self._validate_output()

        return translated_paths

    def _validate_output(self) -> bool:
        """Runs claret-generator.jar to validate grammar and test generation per version subfolder."""
        logger.info("Validating generated .claret files using claret-generator...")
        java_cmd = get_java_cmd()
        jar_path = get_claret_jar_path()

        if not jar_path.exists():
            logger.warning(f"claret-generator.jar not found at {jar_path}. Skipping compilation validation.")
            return True

        import tempfile
        claret_files = list(self.output_dir.rglob("*.claret"))
        target_dirs = sorted(
            list(set(f.parent for f in claret_files)),
            key=lambda d: self._version_sort_key(d.name if d != self.output_dir else None),
        )
        if not target_dirs:
            return True

        all_ok = True
        for tdir in target_dirs:
            rel_name = tdir.relative_to(self.output_dir) if tdir != self.output_dir else "root"
            logger.info(f"Validating specifications in {rel_name}...")
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_src = Path(tmpdir) / "src"
                tmp_out = Path(tmpdir) / "output"
                tmp_src.mkdir(parents=True, exist_ok=True)
                for f in tdir.glob("*.claret"):
                    shutil.copy2(f, tmp_src / f.name)

                success, output = run_claret_generator(
                    input_dir=Path(tmpdir),
                    output_dir=tmp_out,
                    coverage="gt",
                    java_cmd=java_cmd,
                    jar_path=jar_path
                )
                if success:
                    logger.info(f"Validation successful for {rel_name}: all .claret files compiled without errors!")
                else:
                    all_ok = False
                    logger.error(f"Validation encountered warnings or errors in {rel_name}:\n{output}")
        return all_ok

# ------------------------------------------------------------------------------
# CLI Main
# ------------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Translate natural language UCS markdown/text files into formal .claret specifications."
    )
    parser.add_argument(
        "--dirs",
        nargs="+",
        required=True,
        help="One or more directories containing natural language UCS files (e.g. v1/docs v2/docs)."
    )
    parser.add_argument(
        "--output-dir",
        default="claret_src",
        help="Target flat output directory (defaults to 'claret_src')."
    )
    parser.add_argument(
        "--system-name",
        default=None,
        help="System name for systemName clause (auto-detected if omitted)."
    )
    parser.add_argument(
        "--version",
        default="1.0",
        help="Version string for usecase metadata (defaults to '1.0')."
    )
    parser.add_argument(
        "--no-convert",
        action="store_true",
        help="Skip pre-converting .docx/.odt/.pdf/.html/.rtf documents to .md."
    )
    parser.add_argument(
        "--overwrite-md",
        action="store_true",
        help="Overwrite existing .md files during document pre-conversion."
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Disable automatic validation via claret-generator.jar."
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean output-dir before generating new files."
    )

    args = parser.parse_args()

    out_path = Path(args.output_dir)
    if args.clean and out_path.exists():
        logger.info(f"Cleaning existing output directory: {out_path}")
        shutil.rmtree(out_path)

    dir_paths = [Path(d) for d in args.dirs]
    translator = UCSToClaretTranslator(
        dirs=dir_paths,
        output_dir=out_path,
        system_name=args.system_name,
        version=args.version
    )

    result_files = translator.translate_all(
        validate=not args.no_validate,
        no_convert=args.no_convert,
        overwrite_md=args.overwrite_md,
    )
    print("\n" + "=" * 60)
    print(f"Translation complete! {len(result_files)} files written to {out_path.resolve()}:")
    for f in result_files:
        print(f"  - {f.name}")
    print("=" * 60)
    if not args.no_validate and not translator.validation_ok:
        sys.exit(1)

if __name__ == "__main__":
    main()
