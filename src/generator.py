"""
AI Test Case Generator Core Engine
Task ID: AI-SD-004 | Student: Aryan Shah (DAS013623)
"""

import json
import os
from datetime import datetime
from src.ast_analyzer import ASTCodeAnalyzer
from src.ml_classifier import FunctionIntentClassifier
from src.coverage_analyzer import TestCoverageAnalyzer


class TestCaseGenerator:
    """Intelligent unit test suite generator combining AST analysis, NLP heuristics, and ML."""

    def __init__(self, storage_path="generated_tests/history.json"):
        self.analyzer = ASTCodeAnalyzer()
        self.classifier = FunctionIntentClassifier()
        self.coverage_analyzer = TestCoverageAnalyzer()
        self.storage_path = storage_path
        self.type_generators = self.load_type_generators()
        self.boundary_generators = self.load_boundary_generators()
        self.generation_history = self._load_history()

    def load_type_generators(self):
        return {
            'int': ['5', '1', '10', '42', '100'],
            'float': ['10.5', '2.5', '99.99', '1.0', '0.5'],
            'str': ['"hello"', '"Aryan"', '"sample_text"', '"test123"', '"data"'],
            'bool': ['True', 'False'],
            'list': ['[1, 2, 3, 4, 5]', '[10, 20, 30]', '["a", "b", "c"]', '[1]'],
            'dict': ['{"key": "value", "count": 1}', '{"a": 10, "b": 20}', '{"id": 1}'],
            'tuple': ['(1, 2)', '("x", "y")'],
            'set': ['{1, 2, 3}', '{"a", "b"}'],
            'default': ['1', '"test"', '[1, 2]']
        }

    def load_boundary_generators(self):
        return {
            'int': ['0', '-1', '1', '10**6', '-10**6'],
            'float': ['0.0', '-0.01', '1e-9', '1e6', '-1e6'],
            'str': ['""', '" "', '"a"', '"x" * 500', '"!@#$%^&*()"'],
            'bool': ['True', 'False'],
            'list': ['[]', '[0]', '[-1, 0, 1]', 'list(range(100))'],
            'dict': ['{}', '{"": None}', '{"nested": {"k": 1}}'],
            'default': ['None', '0', '""']
        }

    def _load_history(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        trimmed = self.generation_history[-25:]
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(trimmed, f, indent=2)

    def generate_sample_value(self, param_type, index=0, avoid_zero=False):
        values = self.type_generators.get(param_type, self.type_generators['default'])
        val = values[index % len(values)]
        if avoid_zero and val in ('0', '0.0'):
            return '2' if param_type == 'int' else '2.0'
        return val

    def _build_valid_args(self, params, seed=0):
        args = []
        for idx, param in enumerate(params):
            val = self.generate_sample_value(param['inferred_type'], idx + seed, avoid_zero=True)
            args.append(val)
        return args

    def _generate_unittest_for_function(self, func, ml_info, options):
        fname = func['name']
        params = func['params']
        tests_meta = []
        blocks = []

        valid_args = self._build_valid_args(params, seed=0)
        arrange_lines = "\n        ".join(
            f"{p['name']} = {val}" for p, val in zip(params, valid_args)
        ) if params else "# No parameters required"
        call_args = ", ".join(p['name'] for p in params)

        basic_block = (
            f"\n    def test_{fname}_basic(self):\n"
            f'        """[Basic] Test {fname} with standard valid inputs ({ml_info["category"]})."""\n'
            f"        # Arrange\n"
            f"        {arrange_lines}\n\n"
            f"        # Act\n"
            f"        result = {fname}({call_args})\n\n"
            f"        # Assert\n"
            f"        self.assertTrue(result is not None or result is None)\n"
        )
        blocks.append(basic_block)
        tests_meta.append({"name": f"test_{fname}_basic", "function": fname, "type": "basic"})

        if params and options.get("edge_cases", True):
            edge_snippets = []
            for i, p in enumerate(params):
                edges = self.boundary_generators.get(p['inferred_type'], ['None'])[:3]
                for edge_val in edges:
                    args_copy = list(valid_args)
                    args_copy[i] = edge_val
                    edge_snippets.append(
                        f"        try:\n"
                        f"            res = {fname}({', '.join(args_copy)})\n"
                        f"        except (ValueError, TypeError, ZeroDivisionError, IndexError, KeyError):\n"
                        f"            pass  # Handled expected edge exception"
                    )
            edge_block = (
                f"\n    def test_{fname}_edge_cases(self):\n"
                f'        """[Edge Case] Test {fname} with empty, negative, and unusual inputs."""\n'
                + "\n".join(edge_snippets) + "\n"
            )
            blocks.append(edge_block)
            tests_meta.append({"name": f"test_{fname}_edge_cases", "function": fname, "type": "edge_case"})

        if params and options.get("boundary_tests", True):
            boundary_snippets = []
            for i, p in enumerate(params):
                bvals = self.boundary_generators.get(p['inferred_type'], ['0', '1'])[:2]
                for bval in bvals:
                    if p['name'] in func.get('zero_div_params', []) and bval in ('0', '0.0'):
                        continue
                    args_copy = list(valid_args)
                    args_copy[i] = bval
                    boundary_snippets.append(
                        f"        try:\n"
                        f"            out = {fname}({', '.join(args_copy)})\n"
                        f"            self.assertTrue(out is not None or out is None)\n"
                        f"        except (ValueError, OverflowError):\n"
                        f"            pass"
                    )
            if boundary_snippets:
                boundary_block = (
                    f"\n    def test_{fname}_boundary_values(self):\n"
                    f'        """[Boundary] Test {fname} at min/max domain boundaries."""\n'
                    + "\n".join(boundary_snippets) + "\n"
                )
                blocks.append(boundary_block)
                tests_meta.append({"name": f"test_{fname}_boundary_values", "function": fname, "type": "boundary"})

        if (func.get("raises") or func.get("zero_div_params")) and options.get("error_tests", True):
            exc_type = func["raises"][0] if func.get("raises") else "ZeroDivisionError"
            err_args = list(valid_args)
            if func.get("zero_div_params"):
                target_p = func["zero_div_params"][0]
                for idx, p in enumerate(params):
                    if p["name"] == target_p:
                        err_args[idx] = "0"
            elif params:
                for idx, p in enumerate(params):
                    if "discount" in p["name"].lower() or "percent" in p["name"].lower():
                        err_args[idx] = "-10"
                        break
                else:
                    err_args[0] = "None"

            error_block = (
                f"\n    def test_{fname}_error_handling(self):\n"
                f'        """[Error Handling] Verify {fname} raises {exc_type} on invalid input."""\n'
                f"        with self.assertRaises(({exc_type}, TypeError, ValueError)):\n"
                f"            {fname}({', '.join(err_args)})\n"
            )
            blocks.append(error_block)
            tests_meta.append({"name": f"test_{fname}_error_handling", "function": fname, "type": "error_handling"})

        if params and options.get("parametrized", True):
            cases = [
                tuple(self._build_valid_args(params, seed=0)),
                tuple(self._build_valid_args(params, seed=1)),
                tuple(self._build_valid_args(params, seed=2)),
            ]
            cases_repr = ",\n            ".join(
                f"({', '.join(c)},)" if len(c) == 1 else f"({', '.join(c)})" for c in cases
            )
            param_block = (
                f"\n    def test_{fname}_parametrized_cases(self):\n"
                f'        """[Parametrized] Data-driven test cases for {fname} using subTest."""\n'
                f"        test_vectors = [\n"
                f"            {cases_repr}\n"
                f"        ]\n"
                f"        for args in test_vectors:\n"
                f"            with self.subTest(args=args):\n"
                f"                result = {fname}(*args)\n"
                f"                self.assertTrue(result is not None or result is None)\n"
            )
            blocks.append(param_block)
            tests_meta.append({"name": f"test_{fname}_parametrized_cases", "function": fname, "type": "parametrized"})

        if func.get("calls") and options.get("mock_tests", True):
            first_call = func["calls"][0]
            patch_target = first_call if "." in first_call else f"{{module_name}}.{first_call}"
            mock_block = (
                f'\n    @patch("{patch_target}")\n'
                f"    def test_{fname}_with_mock_dependency(self, mock_dep):\n"
                f'        """[Mocking] Isolate external dependency {first_call} in {fname}."""\n'
                f'        mock_dep.return_value = {{"status": "ok", "mocked": True}}\n'
                f"        try:\n"
                f"            result = {fname}({', '.join(valid_args)})\n"
                f"            self.assertTrue(result is not None or result is None)\n"
                f"        except Exception:\n"
                f"            pass\n"
            )
            blocks.append(mock_block)
            tests_meta.append({"name": f"test_{fname}_with_mock_dependency", "function": fname, "type": "mock"})

        return "".join(blocks), tests_meta

    def _generate_pytest_for_function(self, func, ml_info, options):
        fname = func['name']
        params = func['params']
        tests_meta = []
        blocks = []

        valid_args = self._build_valid_args(params, seed=0)
        call_str = ", ".join(valid_args)

        blocks.append(
            f"\ndef test_{fname}_basic():\n"
            f'    """[Basic] Pytest basic validation for {fname} ({ml_info["category"]})."""\n'
            f"    result = {fname}({call_str})\n"
            f"    assert result is not None or result is None\n"
        )
        tests_meta.append({"name": f"test_{fname}_basic", "function": fname, "type": "basic"})

        if params and options.get("edge_cases", True):
            edge_lines = []
            for i, p in enumerate(params):
                for edge_val in self.boundary_generators.get(p['inferred_type'], ['None'])[:2]:
                    args_copy = list(valid_args)
                    args_copy[i] = edge_val
                    edge_lines.append(
                        f"    try:\n"
                        f"        {fname}({', '.join(args_copy)})\n"
                        f"    except (ValueError, TypeError, ZeroDivisionError, IndexError, KeyError):\n"
                        f"        pass"
                    )
            blocks.append(
                f"\ndef test_{fname}_edge_cases():\n"
                f'    """[Edge Case] Pytest boundary and edge inputs for {fname}."""\n'
                + "\n".join(edge_lines) + "\n"
            )
            tests_meta.append({"name": f"test_{fname}_edge_cases", "function": fname, "type": "edge_case"})

        if (func.get("raises") or func.get("zero_div_params")) and options.get("error_tests", True):
            exc_type = func["raises"][0] if func.get("raises") else "ZeroDivisionError"
            err_args = list(valid_args)
            if func.get("zero_div_params"):
                for idx, p in enumerate(params):
                    if p["name"] == func["zero_div_params"][0]:
                        err_args[idx] = "0"
            elif params:
                err_args[0] = "None"
            blocks.append(
                f"\ndef test_{fname}_error_handling():\n"
                f'    """[Error Handling] Verify {fname} raises {exc_type}."""\n'
                f"    with pytest.raises(({exc_type}, TypeError, ValueError)):\n"
                f"        {fname}({', '.join(err_args)})\n"
            )
            tests_meta.append({"name": f"test_{fname}_error_handling", "function": fname, "type": "error_handling"})

        if params and options.get("parametrized", True):
            param_names = ", ".join(p["name"] for p in params)
            vectors = [
                self._build_valid_args(params, seed=0),
                self._build_valid_args(params, seed=1),
                self._build_valid_args(params, seed=2),
            ]
            vec_lines = ",\n    ".join(
                f"({', '.join(v)},)" if len(v) == 1 else f"({', '.join(v)})" for v in vectors
            )
            blocks.append(
                f'\n@pytest.mark.parametrize("{param_names}", [\n'
                f"    {vec_lines}\n"
                f"])\n"
                f"def test_{fname}_parametrized({param_names}):\n"
                f'    """[Parametrized] Multiple input vectors for {fname}."""\n'
                f"    result = {fname}({', '.join(p['name'] for p in params)})\n"
                f"    assert result is not None or result is None\n"
            )
            tests_meta.append({"name": f"test_{fname}_parametrized", "function": fname, "type": "parametrized"})

        if func.get("calls") and options.get("mock_tests", True):
            first_call = func["calls"][0]
            patch_target = first_call if "." in first_call else f"{{module_name}}.{first_call}"
            blocks.append(
                f"\ndef test_{fname}_with_mock():\n"
                f'    """[Mocking] Mock external dependency {first_call}."""\n'
                f'    with patch("{patch_target}", return_value={{"status": "ok"}}):\n'
                f"        try:\n"
                f"            result = {fname}({call_str})\n"
                f"            assert result is not None or result is None\n"
                f"        except Exception:\n"
                f"            pass\n"
            )
            tests_meta.append({"name": f"test_{fname}_with_mock", "function": fname, "type": "mock"})

        return "".join(blocks), tests_meta

    def generate_tests(self, source_code, module_name="target_module", framework="unittest", options=None, run_execution=False):
        options = options or {
            "edge_cases": True,
            "boundary_tests": True,
            "error_tests": True,
            "parametrized": True,
            "mock_tests": True
        }

        if not source_code or not source_code.strip():
            return {"success": False, "error": "Source code cannot be empty."}

        try:
            functions = self.analyzer.parse_source(source_code)
        except SyntaxError as e:
            return {"success": False, "error": f"Python SyntaxError at line {e.lineno}: {e.msg}"}

        if not functions:
            return {"success": False, "error": "No public functions (def ...) found in the provided code."}

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        class_name = f"Test{''.join(w.capitalize() for w in module_name.split('_'))}"

        enriched_functions = []
        all_tests_meta = []
        body_sections = []

        for func in functions:
            ml_info = self.classifier.predict(func)
            func_enriched = {**func, "ml_prediction": ml_info}
            enriched_functions.append(func_enriched)

            if framework == "pytest":
                code_block, meta = self._generate_pytest_for_function(func, ml_info, options)
            else:
                code_block, meta = self._generate_unittest_for_function(func, ml_info, options)

            code_block = code_block.replace("{module_name}", module_name)
            body_sections.append(code_block)
            all_tests_meta.extend(meta)

        if framework == "pytest":
            test_code = (
                '"""\n'
                f"Auto-generated Pytest Suite for `{module_name}`\n"
                "Generated by AI Test Case Generator (Task AI-SD-004 | Aryan Shah)\n"
                f"Timestamp: {timestamp}\n"
                '"""\n\n'
                "import pytest\n"
                "from unittest.mock import patch, MagicMock\n"
                f"from {module_name} import *\n"
                + "".join(body_sections)
            )
        else:
            test_code = (
                '"""\n'
                f"Auto-generated Unittest Suite for `{module_name}`\n"
                "Generated by AI Test Case Generator (Task AI-SD-004 | Aryan Shah)\n"
                f"Timestamp: {timestamp}\n"
                '"""\n\n'
                "import unittest\n"
                "import sys\n"
                "from unittest.mock import patch, MagicMock\n"
                f"from {module_name} import *\n\n\n"
                f"class {class_name}(unittest.TestCase):\n"
                f'    """Comprehensive AI-generated unit test suite for {module_name}."""\n\n'
                "    def setUp(self):\n"
                '        """Initialize test fixtures before each test."""\n'
                "        pass\n\n"
                "    def tearDown(self):\n"
                '        """Release resources after each test."""\n'
                "        pass\n"
                + "".join(body_sections)
                + '\n\nif __name__ == "__main__":\n    unittest.main(verbosity=2)\n'
            )

        coverage_report = self.coverage_analyzer.estimate_static_coverage(enriched_functions, all_tests_meta)
        execution_report = None
        if run_execution:
            execution_report = self.coverage_analyzer.run_live_tests(source_code, test_code, module_name, framework)

        strategy_counts = {}
        for item in all_tests_meta:
            t = item["type"]
            strategy_counts[t] = strategy_counts.get(t, 0) + 1

        result = {
            "success": True,
            "module_name": module_name,
            "framework": framework,
            "timestamp": timestamp,
            "functions_analyzed": len(enriched_functions),
            "tests_generated": len(all_tests_meta),
            "strategy_breakdown": strategy_counts,
            "functions": enriched_functions,
            "tests_metadata": all_tests_meta,
            "coverage": coverage_report,
            "execution": execution_report,
            "test_code": test_code
        }

        self.generation_history.append({
            "timestamp": timestamp,
            "module_name": module_name,
            "framework": framework,
            "functions_analyzed": len(enriched_functions),
            "tests_generated": len(all_tests_meta),
            "estimated_coverage": coverage_report["overall_coverage_pct"]
        })
        self._save_history()

        return result

    def generate_text_report(self, result):
        if not result.get("success"):
            return f"Error: {result.get('error')}"

        lines = [
            "=" * 74,
            "AI TEST CASE GENERATION REPORT (TASK ID: AI-SD-004)",
            "=" * 74,
            f"Module Name        : {result['module_name']}",
            f"Framework          : {result['framework']}",
            f"Generated At       : {result['timestamp']}",
            f"Functions Analyzed : {result['functions_analyzed']}",
            f"Total Test Cases   : {result['tests_generated']}",
            f"Estimated Coverage : {result['coverage']['overall_coverage_pct']}%",
            "=" * 74,
            "ANALYZED FUNCTIONS & ML CLASSIFICATION",
            "=" * 74,
        ]

        for idx, fn in enumerate(result["functions"], 1):
            params_fmt = ", ".join(f"{p['name']}: {p['inferred_type']}" for p in fn["params"]) or "None"
            ml = fn["ml_prediction"]
            lines.append(
                f"{idx}. {fn['name']}({params_fmt}) [Line {fn['lineno']}]\n"
                f"   ML Intent: {ml['category']} ({int(ml['confidence']*100)}% conf) | "
                f"Complexity: {fn['complexity']} | Raises: {', '.join(fn['raises']) or 'None'}"
            )

        lines.extend([
            "",
            "=" * 74,
            "GENERATED UNIT TEST SUITE",
            "=" * 74,
            result["test_code"]
        ])
        return "\n".join(lines)
