"""Интерпретатор УВМ с общей байтовой памятью команд и данных."""

from .encoding import COMMAND_SIZES, OPCODE_BITS


MEMORY_SIZE = 1 << 22
BYTE_MAX = 255
OPCODE_MASK = (1 << OPCODE_BITS) - 1
OPERAND_BITS = {3: 18, 1: 22}
LOAD_CONST = 3
READ_MEM = 15
WRITE_MEM = 1
NEG = 11


class VMError(ValueError):
    """Ошибка загрузки или выполнения программы УВМ."""


class VirtualMachine:
    """Выполнять байтовые команды в единой памяти с нулевого адреса."""

    def __init__(self, code):
        """Загрузить машинный код и очистить память и стек."""
        if len(code) > MEMORY_SIZE:
            raise VMError("Программа не помещается в память")
        self.memory = bytearray(MEMORY_SIZE)
        self.memory[:len(code)] = code
        self.code_length = len(code)
        self.pc = 0
        self.stack = []

    def decode(self):
        """Прочитать очередную команду из общей памяти в поля A и B."""
        start = self.pc
        opcode = self.memory[start] & OPCODE_MASK
        if opcode not in COMMAND_SIZES:
            raise VMError(f"Неизвестная команда {opcode} по адресу {start}")
        size = COMMAND_SIZES[opcode]
        if start + size > self.code_length:
            raise VMError(f"Неполная команда по адресу {start}")
        word = int.from_bytes(self.memory[start:start + size], "little")
        width = OPCODE_BITS + OPERAND_BITS.get(opcode, 0)
        if word >> width:
            raise VMError(f"Ненулевые резервные биты по адресу {start}")
        self.pc += size
        fields = {"A": opcode}
        if opcode in OPERAND_BITS:
            fields["B"] = word >> OPCODE_BITS
        return fields

    def pop(self):
        """Снять операнд со стека с проверкой пустого стека."""
        if not self.stack:
            raise VMError("Стек пуст")
        return self.stack.pop()

    def execute(self, fields):
        """Выполнить базовую команду; унарный минус относится к этапу 4."""
        opcode = fields["A"]
        if opcode == LOAD_CONST:
            self.stack.append(fields["B"])
        elif opcode == READ_MEM:
            address = self.pop()
            if not 0 <= address < MEMORY_SIZE:
                raise VMError(f"Адрес вне памяти: {address}")
            self.stack.append(self.memory[address])
        elif opcode == WRITE_MEM:
            value = self.pop()
            if not 0 <= value <= BYTE_MAX:
                raise VMError(f"Значение не помещается в байт: {value}")
            self.memory[fields["B"]] = value
        elif opcode == NEG:
            raise VMError("Унарный минус будет реализован на этапе 4")

    def run(self):
        """Исполнять команды до достижения конца загруженного кода."""
        while self.pc < self.code_length:
            self.execute(self.decode())
