"""Интеграционные проверки командной строки."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXPECTED = bytes.fromhex("e3 0a 00 0f 21 11 00 00 0b")


class CliTests(unittest.TestCase):
    """Проверить запись, вывод и ошибки ассемблера."""

    def run_cli(self, *args):
        """Запустить приложение из произвольного рабочего каталога."""
        return subprocess.run(
            [str(ROOT / "run.sh"), *map(str, args)], cwd="/tmp",
            capture_output=True, text=True, check=False,
        )

    def test_specification_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            result = self.run_cli(ROOT / "examples/spec.json", output,
                                  "--test-mode")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "Размер двоичного файла: 9 байт\n"
                             "Байты: 0xE3, 0x0A, 0x00, 0x0F, 0x21, "
                             "0x11, 0x00, 0x00, 0x0B\n")
            self.assertEqual(output.read_bytes(), EXPECTED)

    def test_overwrites_output_and_reports_size(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            output.write_bytes(b"existing")
            result = self.run_cli(ROOT / "examples/spec.json", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "Размер двоичного файла: 9 байт\n")
            self.assertEqual(output.read_bytes(), EXPECTED)

    def test_relative_paths_from_caller_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            source.write_text('[{"op":"neg"}]', encoding="utf-8")
            result = subprocess.run(
                [str(ROOT / "run.sh"), "source.json", "out.bin", "--test-mode"],
                cwd=directory, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout,
                             "Размер двоичного файла: 1 байт\nБайты: 0x0B\n")
            output = Path(directory) / "out.bin"
            self.assertEqual(output.read_bytes(), b"\x0b")

    def test_empty_program(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "empty.json"
            output = Path(directory) / "empty.bin"
            source.write_text('[]', encoding="utf-8")
            result = self.run_cli(source, output, "--test-mode")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout,
                             "Размер двоичного файла: 0 байт\nБайты: \n")
            self.assertEqual(output.read_bytes(), b"")

    def test_invalid_input_preserves_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.json"
            output = Path(directory) / "out.bin"
            source.write_text('[{"op":"oops"}]', encoding="utf-8")
            output.write_bytes(b"existing")
            result = self.run_cli(source, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Ошибка", result.stderr)
            self.assertEqual(output.read_bytes(), b"existing")

    def test_source_cannot_be_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            source.write_text('[{"op":"neg"}]', encoding="utf-8")
            alias = Path(directory) / "alias"
            os.link(source, alias)
            for output in (source, alias):
                result = self.run_cli(source, output)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("совпадают", result.stderr)
                self.assertEqual(source.read_text(), '[{"op":"neg"}]')

    def test_unwritable_output_path(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "missing" / "out.bin"
            result = self.run_cli(ROOT / "examples/spec.json", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Ошибка", result.stderr)
            self.assertEqual(result.stdout, "")

    def test_missing_source_and_arguments(self):
        result = self.run_cli("missing.json", "out.bin", "--test-mode")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ошибка", result.stderr)
        self.assertNotEqual(self.run_cli().returncode, 0)


if __name__ == "__main__":
    unittest.main()
