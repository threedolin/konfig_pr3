"""Проверки машинного представления команд УВМ."""

import unittest

from src.assembler import parse_program
from src.encoding import encode_program


class EncodingTests(unittest.TestCase):
    """Проверить примеры и граничные биты операндов."""

    def test_specification_commands(self):
        examples = [
            ({"op": "load_const", "value": 174}, bytes.fromhex("e3 0a 00")),
            ({"op": "read_mem"}, bytes.fromhex("0f")),
            ({"op": "write_mem", "address": 274},
             bytes.fromhex("21 11 00 00")),
            ({"op": "neg"}, bytes.fromhex("0b")),
        ]
        for instruction, expected in examples:
            with self.subTest(instruction=instruction):
                self.assertEqual(encode_program(parse_program([instruction])),
                                 expected)
        source = [instruction for instruction, _ in examples]
        expected = b"".join(code for _, code in examples)
        self.assertEqual(encode_program(parse_program(source)), expected)

    def test_boundaries_and_byte_transitions(self):
        examples = [
            ({"op": "load_const", "value": 0}, "03 00 00"),
            ({"op": "load_const", "value": 15}, "f3 00 00"),
            ({"op": "load_const", "value": 16}, "03 01 00"),
            ({"op": "load_const", "value": 4096}, "03 00 01"),
            ({"op": "load_const", "value": 262143}, "f3 ff 3f"),
            ({"op": "write_mem", "address": 0}, "01 00 00 00"),
            ({"op": "write_mem", "address": 4096}, "01 00 01 00"),
            ({"op": "write_mem", "address": 1048576}, "01 00 00 01"),
            ({"op": "write_mem", "address": 4194303}, "f1 ff ff 03"),
        ]
        for instruction, expected in examples:
            with self.subTest(instruction=instruction):
                result = encode_program(parse_program([instruction]))
                self.assertEqual(result, bytes.fromhex(expected))
        self.assertEqual(encode_program([]), b"")


if __name__ == "__main__":
    unittest.main()
