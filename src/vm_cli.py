"""Командная строка интерпретатора и запись дампа памяти в CSV."""

import argparse
import csv
import os
from pathlib import Path
import sys
import tempfile

from .vm import MEMORY_SIZE, VMError, VirtualMachine


def write_dump(source, destination, memory, start, end):
    """Записать включительный диапазон памяти, сохраняя исходный файл."""
    destination = Path(destination)
    if destination.exists() and os.path.samefile(source, destination):
        raise VMError("Дамп и двоичная программа указывают на один файл")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destination.parent,
            prefix=".vm-", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("address", "value"))
            writer.writerows((address, memory[address])
                             for address in range(start, end + 1))
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    """Прочитать и выполнить программу, затем записать CSV-дамп."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, вариант 18"
    )
    parser.add_argument("binary", help="двоичный файл программы")
    parser.add_argument("dump", help="путь к CSV-файлу дампа")
    parser.add_argument("start", type=int, help="первый адрес диапазона")
    parser.add_argument("end", type=int, help="последний адрес включительно")
    args = parser.parse_args(argv)
    if not 0 <= args.start <= args.end < MEMORY_SIZE:
        parser.error(f"диапазон адресов должен быть от 0 до {MEMORY_SIZE - 1}")
    try:
        code = Path(args.binary).read_bytes()
        machine = VirtualMachine(code)
        machine.run()
        write_dump(args.binary, args.dump, machine.memory, args.start, args.end)
    except (OSError, VMError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    print(f"Дамп адресов {args.start}–{args.end} записан в {args.dump}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
