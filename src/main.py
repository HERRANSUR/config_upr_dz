"""Интерфейс командной строки для конвертера конфигураций."""

import argparse
from pathlib import Path
import sys

from src.parser import ConfigSyntaxError, convert_to_toml


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает и настраивает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Конвертер учебного языка из stdin в файл TOML."
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному файлу TOML.",
    )
    return parser


def main() -> None:
    """Читает конфигурацию из stdin, переводит в TOML и сохраняет."""
    args = build_arg_parser().parse_args()
    source_text = sys.stdin.read()

    try:
        toml_output = convert_to_toml(source_text)
    except ConfigSyntaxError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output)
    output_path.write_text(toml_output, encoding="utf-8")


if __name__ == "__main__":
    main()