#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path


DOG_CRY = r"< woof > U^ェ^U"


HEADER_PATTERN = re.compile(
    r'^--- codecat:file path="(.+)" ---$'
)


def make_output_dir() -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path.cwd() / f"codedog_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=False)
    return output_dir


def is_safe_relative_path(path_text: str) -> bool:
    path = Path(path_text)

    if path.is_absolute():
        return False

    if ".." in path.parts:
        return False

    return True


def restore_files(input_path: Path, output_dir: Path) -> int:
    current_relative_path: Path | None = None
    current_lines: list[str] = []
    restored_count = 0

    def flush_current_file() -> None:
        nonlocal restored_count

        if current_relative_path is None:
            return

        target_path = output_dir / current_relative_path
        target_path.parent.mkdir(parents=True, exist_ok=True)

        target_path.write_text(
            "".join(current_lines),
            encoding="utf-8",
            newline="\n",
        )

        restored_count += 1

    with input_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for line in f:
            line_without_newline = line.rstrip("\r\n")
            match = HEADER_PATTERN.match(line_without_newline)

            if match:
                flush_current_file()

                path_text = match.group(1)

                if not is_safe_relative_path(path_text):
                    raise ValueError(f"Unsafe path detected: {path_text}")

                current_relative_path = Path(path_text)
                current_lines = []
            else:
                if current_relative_path is not None:
                    current_lines.append(line)

    flush_current_file()

    return restored_count


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="codedog",
        description="codecat形式の連結ファイルを、現在のフォルダー内の codedog_日時 フォルダーへ復元します。",
    )

    parser.add_argument(
        "file",
        type=Path,
        nargs="?",
        help="codecatで作成された連結テキストファイル",
    )

    parser.add_argument(
        "-c",
        "--cry",
        action="store_true",
        help=argparse.SUPPRESS,
    )

    args = parser.parse_args()

    if args.cry:
        print(DOG_CRY)
        return

    if args.file is None:
        parser.error("the following arguments are required: file")

    input_path = args.file

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if not input_path.is_file():
        raise ValueError(f"Input path is not a file: {input_path}")

    output_dir = make_output_dir()
    restored_count = restore_files(input_path, output_dir)

    print(f"Restored {restored_count} files into: {output_dir}")


if __name__ == "__main__":
    main()
