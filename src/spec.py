"""Спецификация команд учебной виртуальной машины (УВМ), вариант 2."""

CMD_SIZE = 5
MEM_SIZE = 1024
REG_COUNT = 64

OP_LOAD_CONST = 8
OP_READ_MEM = 1
OP_WRITE_MEM = 6
OP_SUB = 15

MNEMONICS = {
    "load_const": OP_LOAD_CONST,
    "read_mem": OP_READ_MEM,
    "write_mem": OP_WRITE_MEM,
    "sub": OP_SUB,
}

OPCODES = {v: k for k, v in MNEMONICS.items()}

BIT_LAYOUTS = {
    OP_LOAD_CONST: (("A", 0, 4), ("B", 4, 18), ("C", 22, 6)),
    OP_READ_MEM: (("A", 0, 4), ("B", 4, 6), ("C", 10, 6)),
    OP_WRITE_MEM: (("A", 0, 4), ("B", 4, 6), ("C", 10, 6)),
    OP_SUB: (("A", 0, 4), ("B", 4, 6), ("C", 10, 28)),
}
