"""Преобразование полей команд УВМ в машинный код."""


OPCODE_BITS = 4
COMMAND_SIZES = {3: 3, 15: 1, 1: 4, 11: 1}


def encode_program(program):
    """Закодировать команды с младшим байтом первым."""
    result = bytearray()
    for fields in program:
        opcode = fields["A"]
        word = opcode | (fields.get("B", 0) << OPCODE_BITS)
        result.extend(word.to_bytes(COMMAND_SIZES[opcode], "little"))
    return bytes(result)
