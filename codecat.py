#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import TextIO


CAT_CRY = r"< meow > (=^.^=)"


PROGRAM_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".java",
    ".c",
    ".h",
    ".cpp",
    ".hpp",
    ".cs",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".swift",
    ".kt",
    ".kts",
    ".scala",
    ".sh",
    ".bash",
    ".zsh",
    ".fish",
    ".ps1",
    ".pl",
    ".pm",
    ".r",
    ".lua",
    ".sql",
    ".html",
    ".css",
    ".scss",
    ".sass",
    ".xml",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".md",
    ".txt",
}


DEFAULT_EXCLUDE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".vscode",
}


def is_program_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in PROGRAM_EXTENSIONS


def should_skip(relative_path: Path) -> bool:
    return any(part in DEFAULT_EXCLUDE_DIRS for part in relative_path.parts)


def collect_files(base_dir: Path, recursive: bool) -> list[Path]:
    candidates = base_dir.rglob("*") if recursive else base_dir.iterdir()

    files = [
        path
        for path in candidates
        if is_program_file(path)
        and not should_skip(path.relative_to(base_dir))
    ]

    return sorted(files, key=lambda p: str(p.relative_to(base_dir)))


def write_file_with_header(
    path: Path,
    base_dir: Path,
    recursive: bool,
    output: TextIO,
) -> None:
    label = path.relative_to(base_dir) if recursive else Path(path.name)

    print(f'--- codecat:file path="{label.as_posix()}" ---', file=output)

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        content = path.read_text(encoding="utf-8", errors="replace")

    print(content, end="", file=output)
    print("\n", file=output)


def make_desktop_output_path() -> Path:
    desktop = Path.home() / "Desktop"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return desktop / f"codecat_{timestamp}.txt"


def run(output: TextIO, recursive: bool) -> None:
    base_dir = Path.cwd()
    files = collect_files(base_dir, recursive)

    for path in files:
        write_file_with_header(path, base_dir, recursive, output)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="codecat",
        description="現在のフォルダー内のプログラム系ファイルを、codecat形式の見出し付きで連結します。",
    )

    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="サブフォルダーも再帰的に処理し、見出しには相対パスを表示します。",
    )

    parser.add_argument(
        "-d",
        "--desktop",
        action="store_true",
        help="結果を ~/Desktop/codecat_日時.txt に書き出します。",
    )

    parser.add_argument(
        "-c",
        "--cry",
        action="store_true",
        help=argparse.SUPPRESS,
    )

    args = parser.parse_args()

    if args.cry:
        print(CAT_CRY)
        return

    if args.desktop:
        output_path = make_desktop_output_path()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open("w", encoding="utf-8", newline="\n") as output:
            run(output, args.recursive)

        print(f"Written: {output_path}")
    else:
        run(sys.stdout, args.recursive)


if __name__ == "__main__":
    main()
