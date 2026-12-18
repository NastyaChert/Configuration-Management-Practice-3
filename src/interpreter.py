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
    OP_WRITE_MEM,
    REG_COUNT,
)


def decode_instruction(chunk: bytes) -> dict:
    """Декодирует 5 байт машинного кода во внутреннее представление."""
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
    """Виртуальная машина с объединенной памятью и банком регистров."""

    def __init__(self, mem_size: int = MEM_SIZE, reg_count: int = REG_COUNT):
        self.memory = [0] * mem_size
        self.registers = [0] * reg_count
        self.pc = 0
        self.code_end = 0

    def load_program(self, binary_data: bytes) -> None:
        """Загружает байты программы в начало объединенной памяти."""
        if len(binary_data) > len(self.memory):
            raise MemoryError("Размер программы превышает объем памяти УВМ")
        for idx, byte_val in enumerate(binary_data):
            self.memory[idx] = byte_val
        self.code_end = len(binary_data)
        self.pc = 0

    def fetch_command(self) -> dict:
        """Считывает очередную команду из объединенной памяти."""
        chunk = bytes(self.memory[self.pc : self.pc + CMD_SIZE])
        self.pc += CMD_SIZE
        return decode_instruction(chunk)

    def execute_command(self, cmd: dict) -> None:
        """Выполняет одну декодированную команду."""
        opcode = cmd["A"]
        if opcode == OP_LOAD_CONST:
            self.registers[cmd["C"]] = cmd["B"]
        elif opcode == OP_READ_MEM:
            addr = self.registers[cmd["C"]]
            self.registers[cmd["B"]] = self.memory[addr]
        elif opcode == OP_WRITE_MEM:
            addr = self.registers[cmd["B"]]
            self.memory[addr] = self.registers[cmd["C"]]
        else:
            raise NotImplementedError(f"Операция {opcode} не поддерживается")

    def run(self) -> None:
        """Запускает основной цикл интерпретации до конца секции кода."""
        while self.pc < self.code_end:
            cmd = self.fetch_command()
            self.execute_command(cmd)

    def dump_xml(self, start_addr: int, end_addr: int, out_path: str) -> None:
        """Сохраняет срез памяти [start_addr, end_addr] в XML-файл."""
        root = ET.Element("memory")
        for addr in range(start_addr, end_addr + 1):
            cell = ET.SubElement(root, "cell", address=str(addr))
            cell.text = str(self.memory[addr])
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(out_path, encoding="utf-8", xml_declaration=True)

def parse_range(range_str: str) -> tuple: """Разбирает строку диапазона адресов вида 'start:end'."""
parts = range_str.split(":")
if len(parts) != 2:
raise ValueError("Диапазон должен иметь формат start:end")
start, end = int(parts[0]), int(parts[1])
if start < 0 or end >= MEM_SIZE or start > end:
raise ValueError("Некорректные границы диапазона памяти")
return start, end
def main() -> None:
"""Точка входа CLI-приложения интерпретатора."""
parser = argparse.ArgumentParser(description="Интерпретатор УВМ (Вар. 2)")
parser.add_argument("binary", help="Путь к бинарному файлу программы")
parser.add_argument("dump", help="Путь к выходному XML-файлу дампа")
parser.add_argument("range", help="Диапазон адресов памяти (start:end)")
args = parser.parse_args()
start_addr, end_addr = parse_range(args.range)
vm = UVMInterpreter()
vm.load_program(Path(args.binary).read_bytes())
vm.run()
vm.dump_xml(start_addr, end_addr, args.dump)

if name == "main":
main()
