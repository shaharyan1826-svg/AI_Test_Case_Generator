"""
CLI Runner for AI Test Case Generator (Task ID: AI-SD-004)
Usage:
  python cli.py
  python cli.py --file samples/sample_math.py --module sample_math --framework unittest --run
"""

import argparse
import os
from src.generator import TestCaseGenerator


def main():
    parser = argparse.ArgumentParser(description="AI Test Case Generator - AST & ML Based")
    parser.add_argument("--file", type=str, default="samples/sample_math.py", help="Path to Python source file")
    parser.add_argument("--module", type=str, default="sample_math", help="Module name for test imports")
    parser.add_argument("--framework", type=str, choices=["unittest", "pytest"], default="unittest", help="Test framework")
    parser.add_argument("--output", type=str, default="", help="Optional path to save generated test file")
    parser.add_argument("--run", action="store_true", help="Execute generated tests immediately and show output")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: File not found -> {args.file}")
        return

    with open(args.file, "r", encoding="utf-8") as f:
        source_code = f.read()

    gen = TestCaseGenerator()
    result = gen.generate_tests(
        source_code=source_code,
        module_name=args.module,
        framework=args.framework,
        run_execution=args.run
    )

    print(gen.generate_text_report(result))

    if result.get("success"):
        out_path = args.output or f"generated_tests/test_{args.module}.py"
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(result["test_code"])
        print(f"\n[Saved] Generated test suite written to: {out_path}")

        if args.run and result.get("execution"):
            exec_res = result["execution"]
            print("\n" + "=" * 74)
            print(f"LIVE TEST EXECUTION RESULT (Passed: {exec_res['passed']})")
            print("=" * 74)
            print(exec_res["stdout"] or exec_res["stderr"])


if __name__ == "__main__":
    main()
