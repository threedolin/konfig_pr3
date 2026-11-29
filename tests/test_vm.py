"""Проверки выполнения команд в общей памяти УВМ."""

import unittest

from src.assembler import parse_program
from src.encoding import encode_program
from src.vm import MEMORY_SIZE, VMError, VirtualMachine


def assemble(*commands):
    """Преобразовать команды теста в машинный код."""
    return encode_program(parse_program(list(commands)))


class VirtualMachineTests(unittest.TestCase):
    """Проверить базовые операции, общую память и ошибки."""

    def test_stack_and_memory(self):
        code = assemble(
            {"op": "load_const", "value": 255},
            {"op": "write_mem", "address": 100},
            {"op": "load_const", "value": 100},
            {"op": "read_mem"},
        )
        vm = VirtualMachine(code)
        vm.run()
        self.assertEqual(vm.memory[100], 255)
        self.assertEqual(vm.stack, [255])
        self.assertEqual(vm.pc, len(code))

    def test_unified_memory_fetches_modified_code(self):
        code = assemble(
            {"op": "load_const", "value": 0},
            {"op": "load_const", "value": 15},
            {"op": "write_mem", "address": 10},
            {"op": "neg"},
        )
        vm = VirtualMachine(code)
        vm.run()
        self.assertEqual(vm.memory[10], 15)
        self.assertEqual(vm.stack, [code[0]])

    def test_last_address_and_empty_program(self):
        code = assemble({"op": "load_const", "value": 42},
                        {"op": "write_mem", "address": MEMORY_SIZE - 1})
        vm = VirtualMachine(code)
        vm.run()
        self.assertEqual(vm.memory[-1], 42)
        empty = VirtualMachine(b"")
        empty.run()
        self.assertEqual(empty.stack, [])

    def test_invalid_machine_code(self):
        for code in (b"\x00", b"\x03", b"\x01\x00\x00",
                     b"\x03\x00\x40", b"\x1f", b"\x01\x00\x00\x04"):
            with self.subTest(code=code):
                with self.assertRaises(VMError):
                    VirtualMachine(code).run()

    def test_execution_errors(self):
        for commands in (
            [{"op": "read_mem"}],
            [{"op": "write_mem", "address": 0}],
            [{"op": "load_const", "value": 256},
             {"op": "write_mem", "address": 100}],
            [{"op": "neg"}],
        ):
            with self.subTest(commands=commands):
                with self.assertRaises(VMError):
                    VirtualMachine(assemble(*commands)).run()

    def test_oversized_program(self):
        with self.assertRaises(VMError):
            VirtualMachine(bytes(MEMORY_SIZE + 1))


if __name__ == "__main__":
    unittest.main()
