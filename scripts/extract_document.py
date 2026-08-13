#!/usr/bin/env python3
"""Extract bounded, LLM-friendly text from common document formats."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def clean(lines: list[str]) -> str:
    result: list[str] = []
    blank = False
    for value in lines:
        value = re.sub(r" +", " ", value).strip()
        if value:
            result.append(value)
            blank = False
        elif result and not blank:
            result.append("")
            blank = True
    return "\n".join(result).strip()


def xml_text(data: bytes, paragraph_tags: set[str]) -> str:
    root = ET.fromstring(data)
    lines: list[str] = []
    for node in root.iter():
        if local(node.tag) not in paragraph_tags:
            continue
        parts = [item.text or "" for item in node.iter() if local(item.tag) in {"t", "tab", "br"}]
        value = "".join("\t" if local(item.tag) == "tab" else "\n" if local(item.tag) == "br" else item.text or "" for item in node.iter() if local(item.tag) in {"t", "tab", "br"})
        if value.strip() or parts:
            lines.append(value)
    return clean(lines)


def extract_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        names = ["word/document.xml"]
        names += sorted(name for name in archive.namelist() if re.fullmatch(r"word/(header|footer)\d+\.xml", name))
        sections = []
        for name in names:
            if name in archive.namelist():
                label = "Body" if name == "word/document.xml" else Path(name).stem.title()
                sections.append(f"## {label}\n{xml_text(archive.read(name), {'p', 'tc'})}")
        return "\n\n".join(sections)


def cell_ref_to_col(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref.upper())
    value = 0
    for char in letters.group(0) if letters else "A":
        value = value * 26 + ord(char) - 64
    return value - 1


def extract_xlsx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.iter():
                if local(item.tag) == "si":
                    shared.append("".join(node.text or "" for node in item.iter() if local(node.tag) == "t"))
        sheets = sorted(name for name in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name))
        output: list[str] = []
        for index, name in enumerate(sheets, 1):
            root = ET.fromstring(archive.read(name))
            output.append(f"## Sheet {index}")
            for row in (node for node in root.iter() if local(node.tag) == "row"):
                values: list[str] = []
                for cell in (node for node in row if local(node.tag) == "c"):
                    ref = cell.attrib.get("r", "A1")
                    col = cell_ref_to_col(ref)
                    while len(values) < col:
                        values.append("")
                    kind = cell.attrib.get("t")
                    raw = next((node.text or "" for node in cell.iter() if local(node.tag) == "v"), "")
                    if kind == "s" and raw.isdigit() and int(raw) < len(shared):
                        raw = shared[int(raw)]
                    elif kind == "inlineStr":
                        raw = "".join(node.text or "" for node in cell.iter() if local(node.tag) == "t")
                    values.append(raw)
                output.append("\t".join(values).rstrip())
            output.append("")
        return clean(output)


def extract_pptx(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        slides = sorted(
            (name for name in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
            key=lambda name: int(re.search(r"\d+", Path(name).stem).group()),
        )
        result = []
        for index, name in enumerate(slides, 1):
            root = ET.fromstring(archive.read(name))
            text = clean([node.text or "" for node in root.iter() if local(node.tag) == "t"])
            result.append(f"## Slide {index}\n{text}")
        return "\n\n".join(result)


def extract_open_document(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
        lines: list[str] = []
        for node in root.iter():
            if local(node.tag) in {"p", "h", "table-row"}:
                text = "".join(item.text or "" for item in node.iter() if item.text)
                if text.strip():
                    lines.append(text)
        return clean(lines)


def extract_pdf(path: Path) -> str:
    executable = shutil.which("pdftotext")
    if executable:
        result = subprocess.run([executable, "-layout", str(path), "-"], text=True, capture_output=True, check=False)
        if result.returncode == 0:
            return result.stdout.strip()
        raise ValueError(f"pdftotext failed: {result.stderr.strip()}")
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise ValueError("PDF extraction requires pdftotext or the optional pypdf package") from exc
    return "\n\n".join((page.extract_text() or "").strip() for page in PdfReader(path).pages).strip()


def extract(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return "docx", extract_docx(path)
    if suffix == ".xlsx":
        return "xlsx", extract_xlsx(path)
    if suffix == ".pptx":
        return "pptx", extract_pptx(path)
    if suffix in {".odt", ".ods", ".odp"}:
        return suffix[1:], extract_open_document(path)
    if suffix == ".pdf":
        return "pdf", extract_pdf(path)
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig", errors="replace") as stream:
            return "csv", clean(["\t".join(row) for row in csv.reader(stream)])
    if suffix == ".json":
        return "json", json.dumps(json.loads(path.read_text(encoding="utf-8")), indent=2, ensure_ascii=False)
    if suffix in {".html", ".htm", ".xml"}:
        raw = path.read_text(encoding="utf-8", errors="replace")
        return suffix[1:], clean([html.unescape(re.sub(r"<[^>]+>", " ", raw))])
    if suffix in {".txt", ".md", ".rst", ".log", ".yaml", ".yml"}:
        return suffix[1:], path.read_text(encoding="utf-8", errors="replace")
    raise ValueError(f"unsupported file type: {suffix or '(no extension)'}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--max-chars", type=int, default=20000)
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"not a regular file: {args.path}", file=sys.stderr)
        return 2
    try:
        kind, text = extract(args.path)
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    original = len(text)
    truncated = original > args.max_chars
    if truncated:
        text = text[: args.max_chars].rstrip()
    metadata = {"format": kind, "characters": original, "returned_characters": len(text), "truncated": truncated}
    print(json.dumps(metadata, ensure_ascii=False))
    print("---")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
