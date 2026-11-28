"""Командная строка ассемблера учебной виртуальной машины."""

import argparse
import os
from pathlib import Path
import sys
import tempfile

from .assembler import AssemblyError, load_program
from .encoding import encode_program


def write_output(source, output, machine_code):
    """Записать код через временный файл, сохранив исходную программу."""
    destination = Path(output)
    if destination.exists() and os.path.samefile(source, destination):
        raise AssemblyError("Исходный и выходной файлы совпадают")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=".assembler-", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(machine_code)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    """Ассемблировать программу, вывести размер и при необходимости байты."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ, вариант 18"
    )
    parser.add_argument("source", help="путь к JSON-файлу программы")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "--test-mode", action="store_true", help="вывести машинный код"
    )
    args = parser.parse_args(argv)
    try:
        program = load_program(args.source)
        machine_code = encode_program(program)
        write_output(args.source, args.output, machine_code)
    except (AssemblyError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    print(f"Размер двоичного файла: {len(machine_code)} байт")
    if args.test_mode:
        rendered = ", ".join(f"0x{byte:02X}" for byte in machine_code)
        print(f"Байты: {rendered}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
