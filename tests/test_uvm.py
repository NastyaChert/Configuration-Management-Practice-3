"""Модульные тесты для ассемблера и интерпретатора УВМ (вариант 2)."""

import json
from pathlib import Path
import tempfile
import unittest
from src.assembler import assemble_to_bytes, assemble_to_ir
from src.interpreter import UVMInterpreter


class TestUVM(unittest.TestCase):
    """Набор тестов для проверки кодирования и исполнения команд УВМ."""

    def test_spec_encoding(self) -> None:
        """Проверяет соответствие байтов тестам из спецификации."""
        raw = json.loads(Path("programs/spec_test.json").read_text("utf-8"))
        code = assemble_to_bytes(assemble_to_ir(raw))
        expected = bytes(
            [
                0x78, 0x1B, 0xC0, 0x0F, 0x00,
                0x91, 0xC1, 0x00, 0x00, 0x00,
                0x36, 0x5D, 0x00, 0x00, 0x00,
                0xCF, 0x49, 0x0A, 0x00, 0x00,
            ]
        )
        self.assertEqual(code, expected)

    def test_copy_array(self) -> None:
        """Проверяет копирование массива в памяти."""
        raw = json.loads(Path("programs/copy_array.json").read_text("utf-8"))
        vm = UVMInterpreter()
        vm.load_program(assemble_to_bytes(assemble_to_ir(raw)))
        vm.run()
        self.assertEqual(vm.memory[210:214], [10, 20, 40, 40])

    def test_vector_subtraction_cases(self) -> None:
        """Проверяет три примера поэлементного вычитания векторов."""
        cases = [
            ("programs/vector_sub_1.json", [90, 70, 50, 40, 10, -10]),
            ("programs/vector_sub_2.json", [0, 0, 0, 0, 0, 0]),
            ("programs/vector_sub_3.json", [499, 398, 297, 196, 95, -6]),
        ]
        for prog_path, expected_vec in cases:
            raw = json.loads(Path(prog_path).read_text("utf-8"))
            vm = UVMInterpreter()
            vm.load_program(assemble_to_bytes(assemble_to_ir(raw)))
            vm.run()
            self.assertEqual(vm.memory[420:426], expected_vec)

    def test_xml_dump(self) -> None:
        """Проверяет генерацию XML-дампа памяти."""
        raw = json.loads(Path("programs/sub_test.json").read_text("utf-8"))
        vm = UVMInterpreter()
        vm.load_program(assemble_to_bytes(assemble_to_ir(raw)))
        vm.run()
        with tempfile.TemporaryDirectory() as tmp_dir:
            dump_file = Path(tmp_dir) / "dump.xml"
            vm.dump_xml(100, 101, str(dump_file))
            content = dump_file.read_text("utf-8")
            self.assertIn('<cell address="101">27</cell>', content)


if __name__ == "__main__":
    unittest.main()
