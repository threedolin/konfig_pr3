"""Проверки разбора команд и ошибок исходной программы."""

from pathlib import Path
import tempfile
import unittest

from src.assembler import AssemblyError, load_program, parse_program


class AssemblerTests(unittest.TestCase):
    """Проверить поля и границы, указанные в спецификации."""

    def test_specification_example(self):
        path = Path(__file__).resolve().parents[1] / "examples/spec.json"
        self.assertEqual(load_program(path), [
            {"A": 3, "B": 174}, {"A": 15},
            {"A": 1, "B": 274}, {"A": 11},
        ])

    def test_operand_boundaries(self):
        for op, key, bits in [("load_const", "value", 18),
                              ("write_mem", "address", 22)]:
            for value in (0, (1 << bits) - 1):
                with self.subTest(op=op, value=value):
                    self.assertEqual(parse_program([
                        {"op": op, key: value}
                    ])[0]["B"], value)
            for value in (-1, 1 << bits, True, 1.5, "1", None):
                with self.subTest(op=op, value=value):
                    with self.assertRaises(AssemblyError):
                        parse_program([{"op": op, key: value}])

    def test_invalid_structure(self):
        for program in ({}, [1], [{"op": "unknown"}],
                        [{"op": "read_mem", "value": 1}],
                        [{"op": "load_const"}], [{"op": []}]):
            with self.subTest(program=program):
                with self.assertRaises(AssemblyError):
                    parse_program(program)
        self.assertEqual(parse_program([]), [])

    def test_invalid_json_and_duplicate_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "program.json"
            for text in ('[', '[{"op":"neg","op":"read_mem"}]'):
                path.write_text(text, encoding="utf-8")
                with self.subTest(text=text):
                    with self.assertRaises(AssemblyError):
                        load_program(path)
            path.write_bytes(b'\xff')
            with self.assertRaises(AssemblyError):
                load_program(path)
            with self.assertRaises(AssemblyError):
                load_program(path / "missing")


if __name__ == "__main__":
    unittest.main()
