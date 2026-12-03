"""Сквозная проверка трёх программ отрицания векторов."""

import csv
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("vector_positive", [1, 2, 3, 4, 5], [255, 254, 253, 252, 251]),
    ("vector_mixed", [255, 249, 0, 7, 42], [1, 7, 0, 249, 214]),
    ("vector_boundaries", [127, 128, 129, 254, 0], [129, 128, 127, 2, 0]),
)


class VectorProgramsTests(unittest.TestCase):
    """Проверить настоящие файлы программ и созданные CSV-дампы."""

    def test_three_vectors(self):
        with tempfile.TemporaryDirectory() as directory:
            for name, source, expected in CASES:
                with self.subTest(example=name):
                    binary = Path(directory) / f"{name}.bin"
                    dump = Path(directory) / f"{name}.csv"
                    assembled = subprocess.run(
                        [str(ROOT / "run.sh"),
                         str(ROOT / "examples" / f"{name}.json"), str(binary)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(assembled.returncode, 0, assembled.stderr)
                    result = subprocess.run(
                        [str(ROOT / "run_vm.sh"), str(binary), str(dump),
                         "200", "214"],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    with dump.open(encoding="utf-8", newline="") as stream:
                        rows = list(csv.DictReader(stream))
                    self.assertEqual([int(row["address"]) for row in rows],
                                     list(range(200, 215)))
                    values = [int(row["value"]) for row in rows]
                    self.assertEqual(values[:5], source)
                    self.assertEqual(values[5:10], [0] * 5)
                    self.assertEqual(values[10:], expected)


if __name__ == "__main__":
    unittest.main()
