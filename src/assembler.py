"""CLI-ассемблер для учебной виртуальной машины (УВМ)."""

import argparse
import json
from pathlib import Path
from src.spec import BIT_LAYOUTS, MNEMONICS


def parse_instruction(raw_cmd: dict) -> dict:
    """Преобразует словарь команды из JSON во внутреннее представление."""
    op_name = raw_cmd.get("op")
    if op_name not in MNEMONICS:
        raise ValueError(f"Неизвестная операция: {op_name}")

    opcode = MNEMONICS[op_name]
    ir_cmd = {"A": opcode}
    for field_name, _, width in BIT_LAYOUTS[opcode]:
        if field_name == "A":
            continue
        if field_name not in raw_cmd:
            raise ValueError(f"Отсутствует поле {field_name} для {op_name}")
        val = int(raw_cmd[field_name])
        max_val = (1 << width) - 1
        if val < 0 or val > max_val:
            raise ValueError(f"Значение {val} вне диапазона [0, {max_val}]")
        ir_cmd[field_name] = val
    return ir_cmd


def assemble_to_ir(source_data: list) -> list:
    """Транслирует список команд JSON в промежуточное представление."""
    if not isinstance(source_data, list):
        raise ValueError("Программа должна быть JSON-массивом команд")
    return [parse_instruction(item) for item in source_data]


def format_ir_test(ir_list: list) -> str:
    """Форматирует промежуточное представление для режима тестирования."""
    lines = []
    for cmd in ir_list:
        parts = [f"{k}={v}" for k, v in cmd.items()]
        lines.append(", ".join(parts))
    return "\n".join(lines)


def main() -> None:
    """Точка входа CLI-приложения ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 2)")
    parser.add_argument("source", help="Путь к исходному JSON-файлу")
    parser.add_argument("output", help="Путь к двоичному файлу-результату")
    parser.add_argument(
        "-t", "--test", action="store_true", help="Режим тестирования"
    )
    args = parser.parse_args()

    raw_text = Path(args.source).read_text(encoding="utf-8-sig")
    ir_program = assemble_to_ir(json.loads(raw_text))

    if args.test:
        print(format_ir_test(ir_program))


if __name__ == "__main__":
    main()
