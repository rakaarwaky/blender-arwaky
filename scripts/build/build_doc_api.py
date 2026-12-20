#!/usr/bin/env python3
"""Build Blender Python API Markdown documentation from official Blender HTML reference.

Downloads the official ``blender_python_reference_<version>.zip`` archive from
``https://docs.blender.org/api/<version>/`` (or reads a local ZIP), converts the
Sphinx/Furo HTML pages into clean Markdown, and organizes them into the
``docs/blender-python/`` directory structure.

Usage:
    uv run python scripts/build/build_doc_api.py --version 5.3
    uv run python scripts/build/build_doc_api.py --zip-path /path/to/blender_python_reference_5_3.zip
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_VERSION = "5.3"
BASE_URL_TEMPLATE = "https://docs.blender.org/api/{version}/blender_python_reference_{version_tag}.zip"

VOID_ELEMENTS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)

SKIP_ELEMENTS = frozenset({"script", "style", "svg", "button", "noscript"})


def classify_page(stem: str) -> str:
    """Map an HTML page stem to its target subdirectory under docs/blender-python/."""
    if stem == "bmesh" or stem.startswith("bmesh."):
        return "bmesh"
    if stem == "bpy.app" or stem.startswith("bpy.app."):
        return "bpy.app"
    if stem == "bpy.context":
        return "bpy.context"
    if stem == "bpy.data":
        return "bpy.data"
    if stem == "bpy.ops" or stem.startswith("bpy.ops."):
        return "bpy.ops"
    if stem == "bpy.types" or stem.startswith("bpy.types."):
        return "bpy.types"
    if stem in ("bpy.props", "bpy.path", "bpy.utils") or stem.startswith("bpy.utils."):
        return "bpy.utils_props"
    if stem == "gpu" or stem.startswith("gpu.") or stem == "gpu_extras" or stem.startswith("gpu_extras."):
        return "gpu"
    if stem.startswith("info_"):
        return "guides"
    if stem == "mathutils" or stem.startswith("mathutils."):
        return "mathutils"
    return "core"


def _attrs_dict(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
    return {k: (v or "") for k, v in attrs}


def _has_class(attr_map: dict[str, str], cls_name: str) -> bool:
    return cls_name in attr_map.get("class", "").split()


def _extract_main_html(raw_html: str) -> str:
    """Extract the <article role="main" ...>...</article> block from Sphinx Furo HTML."""
    start_match = re.search(r'<article\b[^>]*\brole=["\']main["\'][^>]*>', raw_html)
    if start_match is None:
        start_match = re.search(r'<div\b[^>]*\brole=["\']main["\'][^>]*>', raw_html)
    if start_match is None:
        return raw_html

    start_idx = start_match.end()
    end_tag = "</article>" if start_match.group(0).startswith("<article") else "</div>"
    if end_tag == "</article>":
        end_idx = raw_html.find("</article>", start_idx)
        return raw_html[start_idx:end_idx] if end_idx != -1 else raw_html[start_idx:]

    return raw_html[start_idx:]


class _SphinxMarkdownParser(HTMLParser):
    """Lightweight HTML-to-Markdown converter tailored for Sphinx Furo API docs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.skip_depth = 0
        self.in_pre = False
        self.pre_lang = ""
        self.pre_buf: list[str] = []
        self.in_code = False
        self.code_buf: list[str] = []
        self.link_stack: list[tuple[str, list[str]]] = []
        self.list_stack: list[tuple[str, int]] = []  # ("ul"|"ol", counter)
        self.in_table = False
        self.table_rows: list[list[str]] = []
        self.current_row: list[str] = []
        self.in_cell = False
        self.cell_buf: list[str] = []
        self.cell_is_list = False
        self.dl_stack: list[bool] = []  # True if field-list
        self.dt_stack: list[str] = []  # "field" | "sig" | "plain"
        self.in_dt = False
        self.dt_buf: list[str] = []
        self.in_admonition = False
        self.admonition_title_pending = False

    def _emit(self, text: str) -> None:
        if self.in_pre:
            self.pre_buf.append(text)
        elif self.in_code:
            self.code_buf.append(text)
        elif self.in_dt and self.dt_stack and self.dt_stack[-1] == "sig":
            self.dt_buf.append(text)
        elif self.in_cell:
            self.cell_buf.append(text)
        elif self.link_stack:
            self.link_stack[-1][1].append(text)
        else:
            self.out.append(text)

    def _ensure_blank_line(self) -> None:
        if self.in_pre or self.in_cell or self.link_stack:
            return
        joined = "".join(self.out[-4:])
        if not joined:
            return
        if joined.endswith("\n\n"):
            return
        if joined.endswith("\n"):
            self.out.append("\n")
        else:
            self.out.append("\n\n")

    def _ensure_newline(self) -> None:
        if self.in_pre or self.in_cell or self.link_stack:
            return
        joined = "".join(self.out[-2:])
        if joined and not joined.endswith("\n"):
            self.out.append("\n")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.skip_depth > 0:
            if tag not in VOID_ELEMENTS:
                self.skip_depth += 1
            return

        attr_map = _attrs_dict(attrs)
        classes = set(attr_map.get("class", "").split())

        if tag in SKIP_ELEMENTS:
            if tag not in VOID_ELEMENTS:
                self.skip_depth = 1
            return

        # Skip Sphinx headerlink anchors (the "¶" symbol)
        if tag == "a" and "headerlink" in classes:
            self.skip_depth = 1
            return

        if tag == "div":
            for cls in classes:
                if cls.startswith("highlight-"):
                    lang = cls.removeprefix("highlight-")
                    self.pre_lang = "python" if lang in ("python", "python3", "py", "default") else lang
                    break
            if "admonition" in classes:
                self._ensure_blank_line()
                self.in_admonition = True
                self.admonition_title_pending = True
            return

        if tag == "pre":
            self._ensure_blank_line()
            self.in_pre = True
            self.pre_buf = []
            return

        if tag == "code" and not self.in_pre:
            self.in_code = True
            self.code_buf = []
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._ensure_blank_line()
            level = int(tag[1])
            self._emit("#" * level + " ")
            return

        if tag == "p":
            if self.in_admonition and "admonition-title" in classes:
                self._emit("> **")
                return
            if not self.in_cell and not self.list_stack:
                self._ensure_blank_line()
            if self.in_admonition and not self.admonition_title_pending:
                self._emit("> ")
            return

        if tag == "br":
            self._emit("  \n" if not self.in_cell else " ")
            return

        if tag == "hr":
            self._ensure_blank_line()
            self._emit("---\n\n")
            return

        if tag == "a":
            href = attr_map.get("href", "")
            self.link_stack.append((href, []))
            return

        if tag in ("strong", "b") and not self.in_pre and not self.in_dt:
            self._emit("**")
            return

        if tag in ("em", "i") and not self.in_pre and not self.in_dt:
            self._emit("*")
            return

        if tag == "ul":
            self._ensure_newline()
            self.list_stack.append(("ul", 0))
            return

        if tag == "ol":
            self._ensure_newline()
            self.list_stack.append(("ol", 0))
            return

        if tag == "li":
            if self.in_cell:
                # Inside a table cell: emit a bullet marker, no indentation.
                self._emit(" ")
                self._emit("- ")
            else:
                self._ensure_newline()
                indent = "  " * max(0, len(self.list_stack) - 1)
                if self.list_stack:
                    kind, count = self.list_stack[-1]
                    count += 1
                    self.list_stack[-1] = (kind, count)
                    prefix = f"{count}. " if kind == "ol" else "- "
                else:
                    prefix = "- "
                self._emit(f"{indent}{prefix}")
            return

        if tag == "dl":
            self.dl_stack.append("field-list" in classes)
            self._ensure_blank_line()
            return

        if tag == "dt":
            self._ensure_newline()
            self.in_dt = True
            is_field = self.dl_stack[-1] if self.dl_stack else False
            if is_field:
                self.dt_stack.append("field")
                self._emit("**")
            elif "sig" in classes:
                self.dt_stack.append("sig")
                self.dt_buf = []
            else:
                self.dt_stack.append("plain")
            return

        if tag == "dd":
            self._ensure_newline()
            return

        if tag == "table":
            self._ensure_blank_line()
            self.in_table = True
            self.table_rows = []
            return

        if tag == "tr" and self.in_table:
            self.current_row = []
            return

        if tag in ("th", "td") and self.in_table:
            self.in_cell = True
            self.cell_buf = []
            return

        if tag == "img":
            alt = attr_map.get("alt", "")
            src = attr_map.get("src", "")
            if src:
                self._emit(f"![{alt}]({src})")
            return

    def handle_endtag(self, tag: str) -> None:
        if self.skip_depth > 0:
            self.skip_depth -= 1
            return

        if tag == "pre" and self.in_pre:
            code_text = "".join(self.pre_buf).strip("\n")
            self.in_pre = False
            self.pre_buf = []
            lang = self.pre_lang or "python"
            self.pre_lang = ""
            self._emit(f"```{lang}\n{code_text}\n```\n\n")
            return

        if tag == "code" and self.in_code:
            code_text = "".join(self.code_buf).strip()
            self.in_code = False
            self.code_buf = []
            if code_text:
                if "`" in code_text:
                    self._emit(f"`` {code_text} ``")
                else:
                    self._emit(f"`{code_text}`")
            return

        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._emit("\n\n")
            return

        if tag == "p":
            if self.in_admonition and self.admonition_title_pending:
                self.admonition_title_pending = False
                self._emit(":**\n")
            elif self.in_admonition:
                self._emit("\n")
            elif not self.in_cell and not self.list_stack:
                self._emit("\n\n")
            elif self.list_stack:
                self._emit(" ")
            return

        if tag == "div" and self.in_admonition:
            self.in_admonition = False
            self.admonition_title_pending = False
            self._ensure_blank_line()
            return

        if tag == "a" and self.link_stack:
            href, buf = self.link_stack.pop()
            label = "".join(buf).strip()
            if label:
                self._emit(f"[{label}]({href})" if href else label)
            return

        if tag in ("strong", "b") and not self.in_pre and not self.in_dt:
            self._emit("**")
            return

        if tag in ("em", "i") and not self.in_pre and not self.in_dt:
            self._emit("*")
            return

        if tag in ("ul", "ol") and self.list_stack:
            self.list_stack.pop()
            if not self.list_stack:
                self._emit("\n")
            return

        if tag == "li":
            self._emit("\n")
            return

        if tag == "dt":
            mode = self.dt_stack.pop() if self.dt_stack else "plain"
            self.in_dt = False
            if mode == "field":
                self._emit("** ")
            elif mode == "sig":
                sig_text = " ".join("".join(self.dt_buf).split())
                self.dt_buf = []
                if sig_text:
                    self._emit(f"`{sig_text}`\n\n")
                else:
                    self._emit("\n\n")
            else:
                self._emit("\n\n")
            return

        if tag == "dd":
            self._ensure_blank_line()
            return

        if tag == "dl":
            if self.dl_stack:
                self.dl_stack.pop()
            self._ensure_blank_line()
            return

        if tag in ("th", "td") and self.in_table and self.in_cell:
            cell_text = " ".join("".join(self.cell_buf).split()).replace("|", "\\|")
            self.current_row.append(cell_text)
            self.in_cell = False
            self.cell_buf = []
            return

        if tag == "tr" and self.in_table:
            if self.current_row:
                self.table_rows.append(self.current_row)
            self.current_row = []
            return

        if tag == "table" and self.in_table:
            self.in_table = False
            if self.table_rows:
                col_count = max(len(r) for r in self.table_rows)
                lines: list[str] = []
                for idx, row in enumerate(self.table_rows):
                    padded = row + [""] * (col_count - len(row))
                    lines.append("| " + " | ".join(padded) + " |")
                    if idx == 0:
                        lines.append("| " + " | ".join(["---"] * col_count) + " |")
                self._emit("\n".join(lines) + "\n\n")
            self.table_rows = []
            return

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.in_pre:
            self._emit(data)
            return
        # Collapse internal whitespace/newlines in normal HTML text
        collapsed = re.sub(r"[ \t\r\n]+", " ", data)
        if (
            not collapsed.strip()
            and not self.in_code
            and not self.in_dt
            and not self.link_stack
            and not self.in_cell
            and self.out
            and self.out[-1].endswith(("\n", " "))
        ):
            return
        self._emit(collapsed)

    def handle_entityref(self, name: str) -> None:
        if self.skip_depth > 0:
            return
        self._emit(html.unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        if self.skip_depth > 0:
            return
        self._emit(html.unescape(f"&#{name};"))


def html_to_markdown(stem: str, raw_html: str) -> str:
    """Convert a Blender Sphinx HTML page to Markdown."""
    main_html = _extract_main_html(raw_html)
    parser = _SphinxMarkdownParser()
    parser.feed(main_html)
    parser.close()

    body = "".join(parser.out)
    # Fix any unclosed signature backticks on dt lines if needed, clean whitespace
    lines = [line.rstrip() for line in body.splitlines()]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

    return f"# {stem}\n\n{cleaned}\n"


def _convert_entry(args: tuple[str, bytes, Path]) -> tuple[str, str]:
    """Worker function to convert a single HTML entry and write its Markdown file."""
    stem, raw_bytes, output_dir = args
    raw_html = raw_bytes.decode("utf-8", errors="replace")
    md_text = html_to_markdown(stem, raw_html)
    subdir = classify_page(stem)
    target_dir = output_dir / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / f"{stem}.md"
    target_path.write_text(md_text, encoding="utf-8")
    return subdir, f"{stem}.md"


def _download_zip(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url} -> {dest}")
    req = urllib.request.Request(url, headers={"User-Agent": "blender-arwaky-doc-builder/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out_f:
        total = int(resp.headers.get("Content-Length", "0") or "0")
        downloaded = 0
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            out_f.write(chunk)
            downloaded += len(chunk)
            if total > 0:
                pct = downloaded * 100 // total
                print(f"\r  {downloaded / (1024 * 1024):.1f} / {total / (1024 * 1024):.1f} MB ({pct}%)", end="", flush=True)
    print()
    return dest


def build_docs(
    version: str,
    zip_path: Path | None,
    output_dir: Path,
    cache_dir: Path,
    clean: bool,
    workers: int,
) -> int:
    """Build Blender Python API Markdown docs into ``output_dir``."""
    version_tag = version.replace(".", "_")
    if zip_path is None:
        url = BASE_URL_TEMPLATE.format(version=version, version_tag=version_tag)
        cached_zip = cache_dir / f"blender_python_reference_{version_tag}.zip"
        if cached_zip.exists() and cached_zip.stat().st_size > 0:
            print(f"Using cached ZIP: {cached_zip}")
            zip_path = cached_zip
        else:
            zip_path = _download_zip(url, cached_zip)

    if not zip_path.exists():
        print(f"Error: ZIP file not found: {zip_path}", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)

    tasks: list[tuple[str, bytes, Path]] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for name in zf.namelist():
            # Top-level HTML pages inside the archive root folder (e.g. blender_python_reference_5_3/bpy.types.Object.html)
            if not name.endswith(".html"):
                continue
            parts = name.split("/")
            if len(parts) > 2:
                continue
            stem = Path(name).stem
            try:
                raw_bytes = zf.read(name)
            except zipfile.BadZipFile:
                fallback_url = f"https://docs.blender.org/api/{version}/{Path(name).name}"
                print(f"Warning: Bad CRC in ZIP for {name}; fetching {fallback_url}", file=sys.stderr)
                req = urllib.request.Request(fallback_url, headers={"User-Agent": "blender-arwaky-doc-builder/1.0"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw_bytes = resp.read()
            tasks.append((stem, raw_bytes, output_dir))

    print(f"Converting {len(tasks)} HTML pages -> {output_dir} (workers={workers})...")

    generated_rel_paths: set[Path] = set()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for subdir, filename in pool.map(_convert_entry, tasks, chunksize=32):
            generated_rel_paths.add(Path(subdir) / filename)

    removed_count = 0
    if clean:
        for md_file in output_dir.rglob("*.md"):
            rel = md_file.relative_to(output_dir)
            if rel not in generated_rel_paths:
                md_file.unlink()
                removed_count += 1

    print(f"Done! Generated {len(generated_rel_paths)} Markdown files (removed {removed_count} stale files).")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    project_root = Path(__file__).resolve().parent.parent.parent
    default_output = project_root / "docs" / "blender-python"
    default_cache = Path(os.environ.get("TMPDIR", "/tmp")) / "blender-arwaky-docs"

    parser = argparse.ArgumentParser(
        description="Download and convert Blender Python API HTML reference to Markdown.",
    )
    parser.add_argument(
        "--version",
        default=DEFAULT_VERSION,
        help=f"Blender version to fetch (default: {DEFAULT_VERSION}).",
    )
    parser.add_argument(
        "--zip-path",
        type=Path,
        default=None,
        help="Optional path to a local blender_python_reference_<ver>.zip archive.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_output,
        help=f"Output directory for Markdown docs (default: {default_output}).",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=default_cache,
        help=f"Cache directory for downloaded ZIPs (default: {default_cache}).",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Do not remove stale .md files from previous versions.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=min(8, os.cpu_count() or 4),
        help="Number of worker processes for HTML->Markdown conversion.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    return build_docs(
        version=args.version,
        zip_path=args.zip_path,
        output_dir=args.output_dir,
        cache_dir=args.cache_dir,
        clean=not args.no_clean,
        workers=max(1, args.workers),
    )


if __name__ == "__main__":
    raise SystemExit(main())
