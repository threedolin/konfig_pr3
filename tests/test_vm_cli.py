"""Проверки запуска интерпретатора и CSV-дампа."""

import csv
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class VmCliTests(unittest.TestCase):
    """Проверить копирование массива и обработку ошибок CLI."""

    def run_vm(self, *args):
        """Запустить интерпретатор с указанными аргументами."""
        return subprocess.run(
            [str(ROOT / "run_vm.sh"), *map(str, args)], cwd="/tmp",
            capture_output=True, text=True, check=False,
        )

    def test_copy_array_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy.bin"
            dump = Path(directory) / "dump.csv"
            assembled = subprocess.run(
                [str(ROOT / "run.sh"), str(ROOT / "examples/copy_array.json"),
                 str(binary)], capture_output=True, text=True, check=False,
            )
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = self.run_vm(binary, dump, 200, 214)
            self.assertEqual(result.returncode, 0, result.stderr)
            with dump.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(row["address"]) for row in rows],
                             list(range(200, 215)))
            values = [int(row["value"]) for row in rows]
            self.assertEqual(values[:5], [12, 34, 56, 78, 90])
            self.assertEqual(values[5:10], [0] * 5)
            self.assertEqual(values[10:], values[:5])

    def test_negation_program_end_to_end(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "negate.bin"
            dump = Path(directory) / "negate.csv"
            assembled = subprocess.run(
                [str(ROOT / "run.sh"), str(ROOT / "examples/negate.json"),
                 str(binary)], capture_output=True, text=True, check=False,
            )
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = self.run_vm(binary, dump, 200, 202)
            self.assertEqual(result.returncode, 0, result.stderr)
            with dump.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows, [
                {"address": "200", "value": "42"},
                {"address": "201", "value": "214"},
                {"address": "202", "value": "42"},
            ])

    def test_invalid_range_and_execution_preserve_dump(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bad.bin"
            dump = Path(directory) / "dump.csv"
            binary.write_bytes(b"\x0f")
            dump.write_text("original", encoding="utf-8")
            for start, end in ((0, 1), (2, 1), (-1, 0), (0, 4194304)):
                with self.subTest(start=start, end=end):
                    result = self.run_vm(binary, dump, start, end)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(dump.read_text(), "original")

    def test_input_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "program.bin"
            binary.write_bytes(b"")
            result = self.run_vm(binary, binary, 0, 0)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(binary.read_bytes(), b"")

    def test_missing_files_and_invalid_dump_path(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "program.bin"
            dump = Path(directory) / "missing" / "dump.csv"
            self.assertNotEqual(self.run_vm(binary, dump, 0, 0).returncode, 0)
            binary.write_bytes(b"")
            self.assertNotEqual(self.run_vm(binary, dump, 0, 0).returncode, 0)


if __name__ == "__main__":
    unittest.main()
