"""Интеграционные проверки командной строки."""

from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Проверить запуск, вывод и ошибки без записи машинного кода."""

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
            self.assertEqual(result.stdout, "A=3, B=174\nA=15\n"
                             "A=1, B=274\nA=11\n")
            self.assertFalse(output.exists())

    def test_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            output.write_bytes(b"existing")
            result = self.run_cli(ROOT / "examples/spec.json", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertEqual(output.read_bytes(), b"existing")

    def test_relative_paths_from_caller_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            source.write_text('[{"op":"neg"}]', encoding="utf-8")
            result = subprocess.run(
                [str(ROOT / "run.sh"), "source.json", "out.bin", "--test-mode"],
                cwd=directory, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "A=11\n")

    def test_missing_source_and_arguments(self):
        result = self.run_cli("missing.json", "out.bin", "--test-mode")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Ошибка", result.stderr)
        self.assertNotEqual(self.run_cli().returncode, 0)


if __name__ == "__main__":
    unittest.main()
