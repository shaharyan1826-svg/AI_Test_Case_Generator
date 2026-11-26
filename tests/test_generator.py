"""Unit tests for the AI Test Case Generator system (Task ID: AI-SD-004)."""

import unittest
from src.generator import TestCaseGenerator


class TestAITestCaseGeneratorSystem(unittest.TestCase):
    def setUp(self):
        self.generator = TestCaseGenerator(storage_path="generated_tests/test_history.json")
        self.sample_code = """
def add(a: int, b: int) -> int:
    return a + b

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
"""

    def test_ast_extraction_and_unittest_generation(self):
        result = self.generator.generate_tests(self.sample_code, module_name="sample_math", framework="unittest")
        self.assertTrue(result["success"])
        self.assertEqual(result["functions_analyzed"], 2)
        self.assertGreaterEqual(result["tests_generated"], 6)
        self.assertIn("class TestSampleMath(unittest.TestCase):", result["test_code"])

    def test_pytest_generation_mode(self):
        result = self.generator.generate_tests(self.sample_code, module_name="sample_math", framework="pytest")
        self.assertTrue(result["success"])
        self.assertIn("@pytest.mark.parametrize", result["test_code"])

    def test_syntax_error_handling(self):
        bad_code = "def broken(a, b:\n    return a"
        result = self.generator.generate_tests(bad_code)
        self.assertFalse(result["success"])
        self.assertIn("SyntaxError", result["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
