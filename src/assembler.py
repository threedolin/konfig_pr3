"""Разбор JSON-программы в промежуточное представление команд."""

import json
from pathlib import Path



INSTRUCTIONS = {
    "load_const": (3, "value", 18),
    "read_mem": (15, None, 0),
    "write_mem": (1, "address", 22),
    "neg": (11, None, 0),
}


class AssemblyError(ValueError):
    """Ошибка исходной программы ассемблера."""


def parse_instruction(item, index):
    """Проверить одну команду и вернуть словарь полей A и B."""
    if not isinstance(item, dict):
        raise AssemblyError(f"Команда {index}: ожидается объект JSON")
    op = item.get("op")
    if not isinstance(op, str) or op not in INSTRUCTIONS:
        raise AssemblyError(f"Команда {index}: неизвестная операция {op!r}")
    opcode, operand, bits = INSTRUCTIONS[op]
    expected = {"op", operand} if operand else {"op"}
    if set(item) != expected:
        raise AssemblyError(
            f"Команда {index} ({op}): ожидаются поля "
            f"{', '.join(sorted(expected))}"
        )
    result = {"A": opcode}
    if operand:
        value = item[operand]
        if type(value) is not int or not 0 <= value < (1 << bits):
            raise AssemblyError(
                f"Команда {index}: {operand} должен быть целым числом "
                f"от 0 до {(1 << bits) - 1}"
            )
        result["B"] = value
    return result


def parse_program(data):
    """Преобразовать массив объектов JSON в список полей команд."""
    if not isinstance(data, list):
        raise AssemblyError("Программа должна быть массивом JSON")
    return [parse_instruction(item, i) for i, item in enumerate(data, 1)]


def load_program(path):
    """Прочитать UTF-8 JSON и разобрать программу."""
    try:
        with Path(path).open(encoding="utf-8") as source:
            data = json.load(source, object_pairs_hook=unique_object)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AssemblyError(f"Не удалось прочитать программу: {exc}") from exc
    return parse_program(data)


def unique_object(pairs):
    """Отклонить повторяющиеся поля вместо незаметной перезаписи."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise AssemblyError(f"Повторяющееся поле JSON: {key}")
        result[key] = value
    return result
