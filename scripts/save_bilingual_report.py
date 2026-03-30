#!/usr/bin/env python3
"""Render bilingual Etsy reports from Markdown into Desktop DOCX files."""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^[-*]\s+(.*)$")
NUMBER_RE = re.compile(r"^\d+\.\s+(.*)$")
TABLE_SEPARATOR_RE = re.compile(r"^:?-{3,}:?$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Convert English and Simplified Chinese Etsy markdown reports into "
            "Desktop DOCX files without overwriting existing files."
        )
    )
    parser.add_argument("--en-input", required=True, type=Path, help="English markdown file")
    parser.add_argument("--zh-input", required=True, type=Path, help="Chinese markdown file")
    parser.add_argument(
        "--basename",
        default="etsy-competitor-report",
        help="Base filename used for output documents",
    )
    parser.add_argument(
        "--output-dir",
        default="/Users/phn/Desktop",
        type=Path,
        help="Directory where DOCX files will be written",
    )
    parser.add_argument(
        "--copy-markdown",
        action="store_true",
        help="Also copy the source markdown files into the output directory",
    )
    return parser.parse_args()


def sanitize_basename(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip().lower())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    return cleaned or "etsy-competitor-report"


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    counter = 2
    while True:
        candidate = path.with_name(f"{stem}-{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def set_run_font(run) -> None:
    run.font.name = "Arial"
    run.font.size = Pt(11)

    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:ascii"), "Arial")
    r_fonts.set(qn("w:hAnsi"), "Arial")
    r_fonts.set(qn("w:cs"), "Arial")
    r_fonts.set(qn("w:eastAsia"), "PingFang SC")


def style_paragraph(paragraph) -> None:
    for run in paragraph.runs:
        set_run_font(run)


def normalize_cell(text: str) -> str:
    return text.strip()


def split_table_row(line: str) -> list[str]:
    stripped = line.strip().strip("|")
    return [normalize_cell(cell) for cell in stripped.split("|")]


def is_table_block_start(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2


def is_separator_row(cells: list[str]) -> bool:
    return all(TABLE_SEPARATOR_RE.fullmatch(cell.replace(" ", "")) for cell in cells)


def add_table(doc: Document, lines: list[str]) -> None:
    rows = [split_table_row(line) for line in lines]
    if not rows:
        return

    if len(rows) > 1 and is_separator_row(rows[1]):
        header = rows[0]
        data_rows = rows[2:]
    else:
        header = rows[0]
        data_rows = rows[1:]

    column_count = max(len(header), *(len(row) for row in data_rows), 1)
    table = doc.add_table(rows=1, cols=column_count)
    table.style = "Table Grid"

    for index, value in enumerate(header):
        cell_paragraph = table.rows[0].cells[index].paragraphs[0]
        run = cell_paragraph.add_run(value)
        run.bold = True
        set_run_font(run)

    for row in data_rows:
        cells = table.add_row().cells
        for index in range(column_count):
            value = row[index] if index < len(row) else ""
            cell_paragraph = cells[index].paragraphs[0]
            run = cell_paragraph.add_run(value)
            set_run_font(run)

    doc.add_paragraph("")


def render_markdown_to_docx(markdown_text: str, output_path: Path) -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal_style = document.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(11)

    lines = markdown_text.splitlines()
    index = 0

    while index < len(lines):
        raw_line = lines[index]
        line = raw_line.strip()

        if not line:
            index += 1
            continue

        heading_match = HEADING_RE.match(line)
        if heading_match:
            level = min(len(heading_match.group(1)), 4)
            paragraph = document.add_heading(heading_match.group(2).strip(), level=level)
            style_paragraph(paragraph)
            if level == 1:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            index += 1
            continue

        if is_table_block_start(line):
            table_lines: list[str] = []
            while index < len(lines) and is_table_block_start(lines[index].strip()):
                table_lines.append(lines[index].strip())
                index += 1
            add_table(document, table_lines)
            continue

        bullet_match = BULLET_RE.match(line)
        if bullet_match:
            while index < len(lines):
                current = lines[index].strip()
                current_match = BULLET_RE.match(current)
                if not current_match:
                    break
                paragraph = document.add_paragraph(style="List Bullet")
                run = paragraph.add_run(current_match.group(1).strip())
                set_run_font(run)
                index += 1
            continue

        number_match = NUMBER_RE.match(line)
        if number_match:
            while index < len(lines):
                current = lines[index].strip()
                current_match = NUMBER_RE.match(current)
                if not current_match:
                    break
                paragraph = document.add_paragraph(style="List Number")
                run = paragraph.add_run(current_match.group(1).strip())
                set_run_font(run)
                index += 1
            continue

        paragraph_lines = [line]
        index += 1
        while index < len(lines):
            current = lines[index].strip()
            if not current:
                break
            if HEADING_RE.match(current) or BULLET_RE.match(current) or NUMBER_RE.match(current):
                break
            if is_table_block_start(current):
                break
            paragraph_lines.append(current)
            index += 1

        paragraph = document.add_paragraph(" ".join(paragraph_lines))
        style_paragraph(paragraph)

    document.save(output_path)


def maybe_copy_markdown(source: Path, destination: Path, enabled: bool) -> Path | None:
    if not enabled:
        return None
    target = unique_path(destination)
    shutil.copy2(source, target)
    return target


def main() -> int:
    args = parse_args()

    output_dir = args.output_dir.expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)

    en_input = args.en_input.expanduser().resolve()
    zh_input = args.zh_input.expanduser().resolve()

    basename = sanitize_basename(args.basename)
    en_docx = unique_path(output_dir / f"{basename}-en.docx")
    zh_docx = unique_path(output_dir / f"{basename}-zh-CN.docx")

    render_markdown_to_docx(en_input.read_text(encoding="utf-8"), en_docx)
    render_markdown_to_docx(zh_input.read_text(encoding="utf-8"), zh_docx)

    en_md = maybe_copy_markdown(
        en_input, output_dir / f"{basename}-en.md", enabled=args.copy_markdown
    )
    zh_md = maybe_copy_markdown(
        zh_input, output_dir / f"{basename}-zh-CN.md", enabled=args.copy_markdown
    )

    print(f"English DOCX: {en_docx}")
    print(f"Chinese DOCX: {zh_docx}")
    if en_md is not None:
        print(f"English Markdown: {en_md}")
    if zh_md is not None:
        print(f"Chinese Markdown: {zh_md}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
