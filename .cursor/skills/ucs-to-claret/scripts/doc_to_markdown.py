#!/usr/bin/env python3
"""
doc_to_markdown.py
==================
Converts natural language specification documents (.docx, .odt, .pdf, .html, .htm, .rtf)
to Markdown (.md) in-place: same directory, same filename stem, .md extension.

Usage:
  python doc_to_markdown.py --dirs <dir1> [dir2 ...] [--overwrite]
"""

import os
import re
import sys
import html
import hashlib
import logging
import zipfile
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("doc_to_markdown")

SUPPORTED_DOC_EXTENSIONS = {".docx", ".odt", ".pdf", ".html", ".htm", ".rtf"}

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

KNOWN_SECTION_HEADINGS = {
    "DESCRIÇÃO DO CASO DE USO",
    "DESCRICAO DO CASO DE USO",
    "DOCUMENTOS RELACIONADOS",
    "DIAGRAMA DE CASO DE USO",
    "DIAGRAMA DE CASOS DE USO",
    "ESPECIFICAÇÃO DE CASO DE USO",
    "ESPECIFICAÇÃO DE CASOS DE USO",
    "ATORES",
    "PRÉ-CONDIÇÕES",
    "PRE-CONDICOES",
    "PRÉ-CONDIÇÃO",
    "PRE-CONDICAO",
    "FLUXOS DE EVENTOS",
    "PÓS-CONDIÇÕES",
    "POS-CONDICOES",
    "PÓS-CONDIÇÃO",
    "POS-CONDICAO",
    "PONTOS DE EXTENSÃO",
    "PONTOS DE EXTENSAO",
    "PONTOS DE INCLUSÃO",
    "PONTOS DE INCLUSAO",
    "OBSERVAÇÕES",
    "OBSERVACOES",
    "ESPECIFICAÇÃO DE TELA",
    "ESPECIFICACAO DE TELA",
    "CAMPOS DO CASO DE USO",
    "REGRAS DE NEGÓCIO",
    "REGRAS DE NEGOCIO",
    "MENSAGENS",
}

FLOW_SECTION_PATTERNS = [
    re.compile(r"^fluxos?\s+(?:b[aá]sicos?|principa(?:l|is))\b", re.I),
    re.compile(r"^fluxos?\s+(?:de\s+)?alternativos?\b", re.I),
    re.compile(r"^fluxos?\s+de\s+exce[çc][ãa]o\b", re.I),
]


def _escape_md_cell(text: str) -> str:
    """Escapes pipe characters and normalizes internal whitespace for GFM table cells."""
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    return cleaned.replace("|", "\\|")


def _format_gfm_table(headers: List[str], rows: List[List[str]]) -> List[str]:
    """Formats headers and rows into a uniform-width GFM Markdown table."""
    col_count = max([len(headers)] + [len(r) for r in rows] + [1])
    norm_headers = [_escape_md_cell(headers[i] if i < len(headers) else "") for i in range(col_count)]
    lines = [
        "| " + " | ".join(norm_headers) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for r in rows:
        norm_row = [_escape_md_cell(r[i] if i < len(r) else "") for i in range(col_count)]
        lines.append("| " + " | ".join(norm_row) + " |")
    return lines


def _extract_docx_cell_text(tc: ET.Element) -> str:
    """Extracts text from a Word table cell by joining its paragraphs."""
    paras = []
    for p in tc.findall(f"{W_NS}p"):
        txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
        if txt:
            paras.append(txt)
    return " ".join(paras).strip()


def _is_flow_section_title(text: str) -> bool:
    norm = re.sub(r"\s+", " ", (text or "").strip())
    return any(p.match(norm) for p in FLOW_SECTION_PATTERNS)


def _find_passo_header_index(rows: List[List[str]]) -> int:
    """Returns the row index (0..2) containing the 'Passo' column header, or -1."""
    for idx in range(min(3, len(rows))):
        if any(c.strip().lower() == "passo" for c in rows[idx]):
            return idx
    return -1


def _docx_to_markdown(src_path: Path) -> str:
    """Converts a .docx file to structured GFM Markdown preserving document order."""
    with zipfile.ZipFile(src_path) as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError(f"Missing word/document.xml in {src_path}")
        root = ET.fromstring(zf.read("word/document.xml"))

    body = root.find(f"{W_NS}body")
    if body is None:
        return ""

    out: List[str] = []
    title_emitted = False

    for child in body:
        tag = child.tag.split("}")[-1]

        if tag == "p":
            raw_text = "".join(t.text or "" for t in child.iter(f"{W_NS}t"))
            text = re.sub(r"\s+", " ", raw_text).strip()
            if not text:
                continue

            pstyle = ""
            ps = child.find(f"{W_NS}pPr/{W_NS}pStyle")
            if ps is not None:
                pstyle = ps.attrib.get(f"{W_NS}val", "")
            pstyle_lower = pstyle.lower()

            # Top-level UC title detection before any # heading is emitted
            if not title_emitted and re.match(r"^(?:\[?\s*(?:E?UC|CDU)[\s_\-]?\d+|EUC_\d+)", text, re.I):
                out.append(f"# {text}")
                out.append("")
                title_emitted = True
                continue

            if "heading1" in pstyle_lower or "ttulo1" in pstyle_lower or "titulo1" in pstyle_lower:
                out.append(f"# {text}")
                out.append("")
                title_emitted = True
            elif _is_flow_section_title(text):
                out.append(f"### {text}")
                out.append("")
            elif text.upper().rstrip(":") in KNOWN_SECTION_HEADINGS:
                out.append(f"## {text.rstrip(':')}")
                out.append("")
            elif "heading2" in pstyle_lower or "ttulo2" in pstyle_lower or "titulo2" in pstyle_lower:
                out.append(f"## {text}")
                out.append("")
            elif "heading3" in pstyle_lower or "ttulo3" in pstyle_lower or "titulo3" in pstyle_lower:
                out.append(f"### {text}")
                out.append("")
            else:
                out.append(text)
                out.append("")

        elif tag == "tbl":
            rows: List[List[str]] = []
            for tr in child.findall(f"{W_NS}tr"):
                cells = [_extract_docx_cell_text(tc) for tc in tr.findall(f"{W_NS}tc")]
                if cells:
                    rows.append(cells)
            if not rows:
                continue

            # Single-row section banner table (e.g. CTIS ['Atores', ''], ['Pré-Condição', ''])
            if len(rows) == 1:
                non_empty = [c for c in rows[0] if c.strip()]
                if len(non_empty) == 1:
                    banner = non_empty[0].strip()
                    if _is_flow_section_title(banner):
                        out.append(f"### {banner}")
                    else:
                        out.append(f"## {banner}")
                    out.append("")
                    continue

            passo_idx = _find_passo_header_index(rows)
            if passo_idx >= 0:
                # Flow table (MDS or CTIS layout)
                if passo_idx == 0:
                    headers = rows[0]
                    data_rows = rows[1:]
                elif passo_idx == 1:
                    r0_text = " ".join(c for c in rows[0] if c.strip()).strip()
                    if r0_text:
                        if _is_flow_section_title(r0_text):
                            out.append(f"### {r0_text}")
                        else:
                            out.append(f"#### {r0_text}")
                        out.append("")
                    headers = rows[1]
                    data_rows = rows[2:]
                else:  # passo_idx == 2
                    r0_text = " ".join(c for c in rows[0] if c.strip()).strip()
                    r1_text = " ".join(c for c in rows[1] if c.strip()).strip()
                    if r0_text:
                        out.append(f"### {r0_text}" if _is_flow_section_title(r0_text) else f"#### {r0_text}")
                        out.append("")
                    if r1_text:
                        out.append(f"#### {r1_text}")
                        out.append("")
                    headers = rows[2]
                    data_rows = rows[3:]

                # Auto-populate blank ID column from Word numbering when empty
                id_col = next((i for i, h in enumerate(headers) if h.strip().lower() == "id"), None)
                filled_rows: List[List[str]] = []
                step_counter = 1
                for r in data_rows:
                    if not any(c.strip() for c in r):
                        continue
                    row_copy = list(r)
                    while len(row_copy) < len(headers):
                        row_copy.append("")
                    if id_col is not None and not row_copy[id_col].strip():
                        row_copy[id_col] = str(step_counter)
                    step_counter += 1
                    filled_rows.append(row_copy)

                out.extend(_format_gfm_table(headers, filled_rows))
                out.append("")
            else:
                # Generic table: check if row 0 is a single-cell banner above content/headers
                r0_non_empty = [c.strip() for c in rows[0] if c.strip()]
                if len(rows) >= 2 and len(r0_non_empty) == 1 and (
                    len(rows) == 2 or len(rows[1]) > 1
                ):
                    banner = r0_non_empty[0]
                    if banner.upper() in KNOWN_SECTION_HEADINGS or "pré-cond" in banner.lower() or "pós-cond" in banner.lower():
                        out.append(f"## {banner}")
                    else:
                        out.append(f"### {banner}")
                    out.append("")
                    if len(rows) == 2 and len([c for c in rows[1] if c.strip()]) <= 1:
                        body_txt = " ".join(c for c in rows[1] if c.strip()).strip()
                        if body_txt:
                            out.append(body_txt)
                            out.append("")
                    else:
                        out.extend(_format_gfm_table(rows[1], rows[2:]))
                        out.append("")
                else:
                    out.extend(_format_gfm_table(rows[0], rows[1:]))
                    out.append("")

    if not title_emitted:
        stem_title = re.sub(r"\s*\(\d+\)\s*$", "", src_path.stem).replace("_", " ").strip()
        out.insert(0, f"# {stem_title}")
        out.insert(1, "")

    return "\n".join(out).rstrip() + "\n"


def _odt_to_markdown(src_path: Path) -> str:
    """Converts an .odt document to Markdown via content.xml."""
    TEXT_NS = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
    TABLE_NS = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
    OFFICE_NS = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"

    with zipfile.ZipFile(src_path) as zf:
        root = ET.fromstring(zf.read("content.xml"))

    body_text = root.find(f".//{OFFICE_NS}text")
    if body_text is None:
        return ""

    out: List[str] = []
    for child in body_text:
        if child.tag == f"{TEXT_NS}h":
            lvl = int(child.attrib.get(f"{TEXT_NS}outline-level", "1") or "1")
            txt = re.sub(r"\s+", " ", "".join(child.itertext())).strip()
            if txt:
                out.append(f"{'#' * min(max(lvl, 1), 6)} {txt}")
                out.append("")
        elif child.tag == f"{TEXT_NS}p":
            txt = re.sub(r"\s+", " ", "".join(child.itertext())).strip()
            if txt:
                out.append(txt)
                out.append("")
        elif child.tag == f"{TABLE_NS}table":
            rows: List[List[str]] = []
            for tr in child.findall(f"{TABLE_NS}table-row"):
                cells = [
                    re.sub(r"\s+", " ", "".join(tc.itertext())).strip()
                    for tc in tr.findall(f"{TABLE_NS}table-cell")
                ]
                if cells:
                    rows.append(cells)
            if rows:
                out.extend(_format_gfm_table(rows[0], rows[1:]))
                out.append("")

    return "\n".join(out).rstrip() + "\n"


def _html_to_markdown(src_path: Path) -> str:
    """Converts an .html/.htm file to Markdown."""
    raw = src_path.read_text(encoding="utf-8", errors="replace")
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        out: List[str] = []
        body = soup.body or soup
        for el in body.find_all(["h1", "h2", "h3", "h4", "p", "li", "table"], recursive=True):
            if el.find_parent("table") and el.name != "table":
                continue
            if el.name.startswith("h"):
                lvl = int(el.name[1])
                txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
                if txt:
                    out.extend([f"{'#' * lvl} {txt}", ""])
            elif el.name == "p":
                txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
                if txt:
                    out.extend([txt, ""])
            elif el.name == "li":
                txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
                if txt:
                    out.append(f"- {txt}")
            elif el.name == "table":
                rows: List[List[str]] = []
                for tr in el.find_all("tr"):
                    cells = [re.sub(r"\s+", " ", c.get_text(" ", strip=True)) for c in tr.find_all(["th", "td"])]
                    if cells:
                        rows.append(cells)
                if rows:
                    out.extend(_format_gfm_table(rows[0], rows[1:]))
                    out.append("")
        return "\n".join(out).rstrip() + "\n"
    except ImportError:
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", raw, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", "\n", text)
        text = html.unescape(text)
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
        return "\n".join(ln for ln in lines if ln) + "\n"


def _rtf_to_markdown(src_path: Path) -> str:
    """Converts a basic .rtf file to plain Markdown text."""
    raw = src_path.read_text(encoding="latin-1", errors="replace")
    text = re.sub(r"\{\\[^{}]*\}", "", raw)
    text = re.sub(r"\\par[d]?\b", "\n", text)
    text = re.sub(r"\\'([0-9a-fA-F]{2})", lambda m: bytes.fromhex(m.group(1)).decode("latin-1"), text)
    text = re.sub(r"\\[a-zA-Z]+-?\d*\s?", "", text)
    text = text.replace("{", "").replace("}", "")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln) + "\n"


def _pdf_to_markdown(src_path: Path) -> str:
    """Converts a .pdf document to Markdown using pypdf."""
    from pypdf import PdfReader
    reader = PdfReader(str(src_path))
    out: List[str] = [f"# {src_path.stem}", ""]
    for idx, page in enumerate(reader.pages, start=1):
        txt = (page.extract_text() or "").strip()
        if txt:
            out.append(f"<!-- Page {idx} -->")
            out.append(txt)
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_document_markdown(src_path: Path) -> str:
    """Dispatches conversion to the appropriate parser based on file extension."""
    ext = src_path.suffix.lower()
    if ext == ".docx":
        return _docx_to_markdown(src_path)
    if ext == ".odt":
        return _odt_to_markdown(src_path)
    if ext in {".html", ".htm"}:
        return _html_to_markdown(src_path)
    if ext == ".rtf":
        return _rtf_to_markdown(src_path)
    if ext == ".pdf":
        return _pdf_to_markdown(src_path)
    raise ValueError(f"Unsupported document extension: {ext} ({src_path})")


def convert_document_to_markdown(
    src_path: Path,
    overwrite: bool = False,
    content_cache: Optional[Dict[str, str]] = None,
) -> Path:
    """
    Converts src_path to <src_path.parent>/<src_path.stem>.md (same name, folder, .md extension).
    Uses SHA-256 content_cache when provided to avoid re-parsing byte-identical documents.
    """
    src_path = Path(src_path)
    md_path = src_path.with_suffix(".md")
    if md_path.exists() and not overwrite:
        logger.info(f"Markdown already exists (skipping): {md_path.name}")
        return md_path

    file_hash = hashlib.sha256(src_path.read_bytes()).hexdigest()
    if content_cache is not None and file_hash in content_cache:
        md_content = content_cache[file_hash]
        logger.info(f"Converted via SHA-256 cache ({file_hash[:8]}): {src_path.name} -> {md_path.name}")
    else:
        md_content = render_document_markdown(src_path)
        if content_cache is not None:
            content_cache[file_hash] = md_content
        logger.info(f"Converted document: {src_path.name} -> {md_path.name}")

    md_path.write_text(md_content, encoding="utf-8")
    return md_path


def convert_documents_in_dirs(dirs: List[Path], overwrite: bool = False) -> List[Path]:
    """Discovers non-Markdown specification documents in dirs and converts each in-place to .md."""
    candidates: List[Path] = []
    for d in dirs:
        d = Path(d)
        if d.is_file():
            if d.suffix.lower() in SUPPORTED_DOC_EXTENSIONS:
                candidates.append(d)
        elif d.is_dir():
            for root, _, files in os.walk(d):
                for f in files:
                    p = Path(root) / f
                    if p.suffix.lower() in SUPPORTED_DOC_EXTENSIONS:
                        candidates.append(p)

    candidates = sorted(set(candidates))
    if not candidates:
        return []

    cache: Dict[str, str] = {}
    converted: List[Path] = []
    for src in candidates:
        converted.append(convert_document_to_markdown(src, overwrite=overwrite, content_cache=cache))
    return converted


def main():
    parser = argparse.ArgumentParser(
        description="Convert .docx/.odt/.pdf/.html/.rtf documents to .md in the same folder with the same filename."
    )
    parser.add_argument("--dirs", nargs="+", required=True, help="Directories or files to convert.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .md files.")
    args = parser.parse_args()

    converted = convert_documents_in_dirs([Path(d) for d in args.dirs], overwrite=args.overwrite)
    print(f"Converted {len(converted)} document(s) to Markdown.")


if __name__ == "__main__":
    main()
