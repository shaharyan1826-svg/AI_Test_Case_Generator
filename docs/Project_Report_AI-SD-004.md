# Project Report: AI Test Case Generator

**Task ID:** AI-SD-004  
**Student Name:** Aryan Shah  
**Student Code:** DAS013623  
**Internship:** Free Online AI & Data Science Internship — Data Alcott Systems  

---

## 1. Problem Statement & Objective
Manual unit test authoring is time-consuming and frequently misses boundary conditions or exception paths. This project automates test suite synthesis directly from Python source files by combining **Abstract Syntax Tree (AST)** static analysis, **NLP parameter heuristics**, and **Scikit-learn machine learning classification**.

## 2. System Architecture
1. **AST Analyzer (`src/ast_analyzer.py`):** Walks the Python AST (`ast.FunctionDef`, `ast.Raise`, `ast.BinOp`, `ast.Call`) to extract signatures, type hints, default arguments, cyclomatic complexity, and external dependencies.
2. **ML Intent Classifier (`src/ml_classifier.py`):** Uses a Scikit-learn `TfidfVectorizer` + `MultinomialNB` pipeline trained on software engineering function signatures to classify each function into domains (`arithmetic`, `validation`, `string_ops`, `collection_ops`, `io_external`, `data_transform`) and recommend testing strategies.
3. **Test Synthesis Engine (`src/generator.py`):** Generates formatted `unittest` classes or `pytest` modules including basic tests, boundary/edge-case tests, `assertRaises` error tests, parametrized data vectors, and `@patch` mock tests.
4. **Coverage & Live Runner (`src/coverage_analyzer.py`):** Computes branch coverage metrics and runs generated tests in an isolated sandbox subprocess.
5. **Flask Web Dashboard (`app.py`) & CLI (`cli.py`):** Provides both a visual web UI and command-line automation.

## 3. Conclusion
The completed system satisfies all core and bonus deliverables for Task `AI-SD-004`, reducing boilerplate test-writing effort while improving edge-case and exception coverage.
