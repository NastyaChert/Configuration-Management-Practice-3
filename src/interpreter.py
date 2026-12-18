"""Интерпретатор учебной виртуальной машины (УВМ), вариант 2."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
from src.spec import (
    BIT_LAYOUTS,
    CMD_SIZE,
    MEM_SIZE,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_SUB,
    OP_WRITE_MEM,
    REG_COUNT,
)


def decode_instruction(chunk: bytes) -> dict:
    """Декодирует 5 байт машинного кода в IR."""
    packed = int.from_bytes(chunk, byteorder="little")
    opcode = packed & 0x0F
    if opcode not in BIT_LAYOUTS:
        raise ValueError(f"Неизвестный код операции: {opcode}")

    ir_cmd = {}
    for field_name, offset, width in BIT_LAYOUTS[opcode]:
        mask = (1 << width) - 1
        ir_cmd[field_name] = (packed >> offset) & mask
    return ir_cmd


class UVMInterpreter:
    """Виртуальная машина с объединенной памятью и регистрами."""

    def __init__(self, mem_size: int = MEM_SIZE, reg_count: int = REG_COUNT):
        self.memory = [0] * mem_size
        self.registers = [0] * reg_count
        self.pc = 0
        self.code_end = 0

    def load_program(self, binary_data: bytes) -> None:
        """Загружает байты программы в объединенную память."""
        if len(binary_data) > len(self.memory):
            raise MemoryError("Программа превышает память УВМ")
        for idx, byte_val in enumerate(binary_data):
            self.memory[idx] = byte_val
        self.code_end = len(binary_data)
        self.pc = 0

    def fetch_command(self) -> dict:
        """Считывает и декодирует очередную команду."""
        chunk = bytes(self.memory[self.pc : self.pc + CMD_SIZE])
        self.pc += CMD_SIZE
        return decode_instruction(chunk)

    def execute_command(self, cmd: dict) -> None:
        """Выполняет одну команду УВМ."""
        opcode = cmd["A"]
        if opcode == OP_LOAD_CONST:
            self.registers[cmd["C"]] = cmd["B"]
        elif opcode == OP_READ_MEM:
            addr = self.registers[cmd["C"]]
            self.registers[cmd["B"]] = self.memory[addr]
        elif opcode == OP_WRITE_MEM:
            addr = self.registers[cmd["B"]]
            self.memory[addr] = self.registers[cmd["C"]]
        elif opcode == OP_SUB:
            self.registers[cmd["B"]] -= self.memory[cmd["C"]]
        else:
            raise NotImplementedError(f"Неизвестный опкод: {opcode}")

    def run(self) -> None:
        """Выполняет программу до конца секции кода."""
        while self.pc < self.code_end:
            self.execute_command(self.fetch_command())

    def dump_xml(self, start_addr: int, end_addr: int, out_path: str) -> None:
        """Сохраняет дамп памяти в XML-файл."""
        root = ET.Element("memory")
        for addr in range(start_addr, end_addr + 1):
            cell = ET.SubElement(root, "cell", address=str(addr))
            cell.text = str(self.memory[addr])
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(out_path, encoding="utf-8", xml_declaration=True)


def parse_range(range_str: str) -> tuple:
    """Разбирает строку диапазона адресов 'start:end'."""
    parts = range_str.split(":")
    if len(parts) != 2:
        raise ValueError("Диапазон должен иметь формат start:end")
    start, end = int(parts[0]), int(parts[1])
    if start < 0 or end >= MEM_SIZE or start > end:
        raise ValueError("Некорректные границы диапазона")
    return start, end


def main() -> None:
    """Точка входа CLI-интерпретатора."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("binary", help="Бинарный файл программы")
    parser.add_argument("dump", help="Выходной XML-файл дампа")
    parser.add_argument("range", help="Диапазон памяти (start:end)")
    args = parser.parse_args()

    start_addr, end_addr = parse_range(args.range)
    vm = UVMInterpreter()
    vm.load_program(Path(args.binary).read_bytes())
    vm.run()
    vm.dump_xml(start_addr, end_addr, args.dump)


if __name__ == "__main__":
    main()
