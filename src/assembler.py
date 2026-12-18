"""CLI-ассемблер для учебной виртуальной машины (УВМ)."""

import argparse
import json
from pathlib import Path
from src.spec import BIT_LAYOUTS, CMD_SIZE, MNEMONICS


def parse_instruction(raw_cmd: dict) -> dict:
    """Преобразует словарь команды из JSON в IR."""
    op_name = raw_cmd.get("op")
    if op_name not in MNEMONICS:
        raise ValueError(f"Неизвестная операция: {op_name}")

    opcode = MNEMONICS[op_name]
    ir_cmd = {"A": opcode}
    for field_name, _, width in BIT_LAYOUTS[opcode]:
        if field_name == "A":
            continue
        if field_name not in raw_cmd:
            raise ValueError(f"Нет поля {field_name}")
        val = int(raw_cmd[field_name])
        max_val = (1 << width) - 1
        if val < 0 or val > max_val:
            raise ValueError(f"Значение {val} вне [0, {max_val}]")
        ir_cmd[field_name] = val
    return ir_cmd


def assemble_to_ir(source_data: list) -> list:
    """Транслирует JSON-программу в IR."""
    if not isinstance(source_data, list):
        raise ValueError("Ожидается JSON-массив команд")
    return [parse_instruction(item) for item in source_data]


def encode_instruction(ir_cmd: dict) -> bytes:
    """Кодирует одну команду IR в 5 байт."""
    opcode = ir_cmd["A"]
    packed = 0
    for field_name, offset, width in BIT_LAYOUTS[opcode]:
        mask = (1 << width) - 1
        packed |= (ir_cmd[field_name] & mask) << offset
    return packed.to_bytes(CMD_SIZE, byteorder="little")


def assemble_to_bytes(ir_list: list) -> bytes:
    """Преобразует список команд IR в машинный код."""
    return b"".join(encode_instruction(cmd) for cmd in ir_list)


def format_bytes_test(machine_code: bytes) -> str:
    """Форматирует байты в шестнадцатеричный вид."""
    lines = []
    for idx in range(0, len(machine_code), CMD_SIZE):
        chunk = machine_code[idx : idx + CMD_SIZE]
        lines.append(", ".join(f"0x{b:02X}" for b in chunk))
    return "\n".join(lines)


def main() -> None:
    """Точка входа CLI-ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    parser.add_argument("source", help="Входной JSON-файл")
    parser.add_argument("output", help="Выходной бинарный файл")
    parser.add_argument("-t", "--test", action="store_true")
    args = parser.parse_args()

    raw = Path(args.source).read_text(encoding="utf-8")
    ir_prog = assemble_to_ir(json.loads(raw))
    code = assemble_to_bytes(ir_prog)
    Path(args.output).write_bytes(code)
    print(f"Ассемблировано команд: {len(ir_prog)}")
    if args.test:
        print(format_bytes_test(code))


if __name__ == "__main__":
    main()
