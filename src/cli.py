"""Командная строка ассемблера, этап 1."""

import argparse
import sys

from .assembler import AssemblyError, load_program


def main(argv=None):
    """Прочитать программу и при необходимости вывести её поля."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ, вариант 18: промежуточное представление"
    )
    parser.add_argument("source", help="путь к JSON-файлу программы")
    parser.add_argument("output", help="путь к будущему двоичному файлу")
    parser.add_argument(
        "--test-mode", action="store_true", help="вывести поля команд"
    )
    args = parser.parse_args(argv)
    try:
        program = load_program(args.source)
    except AssemblyError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    if args.test_mode:
        for fields in program:
            rendered = (f"{name}={value}" for name, value in fields.items())
            print(", ".join(rendered))
    return 0


if __name__ == "__main__":
    sys.exit(main())
