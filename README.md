# AI Test Case Generator (AST, NLP & Machine Learning)

**Internship Task ID:** `AI-SD-004`  
**Organization:** Data Alcott Systems (`https://www.dataalcott.com`)  
**Developer:** Aryan Shah (`Student Code: DAS013623`)  
**Domain:** Software Development Assistance / AI & Data Science  

---

## Overview

The **AI Test Case Generator** parses Python source code using Python's built-in `ast` module, infers parameter data types via type annotations and NLP keyword heuristics, classifies function intent using **Scikit-learn (TF-IDF + Multinomial Naive Bayes)**, and synthesizes runnable `unittest` or `pytest` suites covering basic, edge-case, boundary-value, exception-handling, parametrized, and mock-isolated test scenarios.

---

## Features Implemented

### Core Features
- **AST Code Parsing (`src/ast_analyzer.py`):** Extracts function names, parameter lists, type annotations, default values, raised exceptions, zero-division risks, and cyclomatic complexity.
- **NLP Type Inference & ML Classification (`src/ml_classifier.py`):** Predicts semantic function categories (`arithmetic`, `validation`, `string_ops`, `collection_ops`, `io_external`, `data_transform`) with confidence scores.
- **Automated Unit Test Generation (`src/generator.py`):** Produces clean Arrange-Act-Assert unit tests.
- **Edge Case & Boundary Testing:** Automatically tests empty strings/lists, zero, negative numbers, `None`, and extreme bounds.
- **Test Data & Report Generation:** Outputs structured text reports and stores generation history in JSON (`generated_tests/history.json`).

### Bonus Features
- **Mock Object Generation (`unittest.mock.patch`):** Detects external API/function calls and generates isolated mock test cases.
- **Parametrized Tests:** Generates `unittest` `subTest` vectors and `@pytest.mark.parametrize` suites.
- **Coverage & Live Execution Analysis (`src/coverage_analyzer.py`):** Estimates branch coverage and executes generated suites live.
- **Dual Test Framework Support:** Switch seamlessly between `unittest` and `pytest`.
- **Interactive Flask Web Interface (`app.py`):** Full browser dashboard with sample loader, live runner, and `.py` export.
- **CI/CD Pipeline (`.github/workflows/ci.yml`):** Automated GitHub Actions workflow.

---

## Windows Command Prompt (CMD) Setup & Execution

```cmd
cd D:\AI-Test-Case-Generator-AI-SD-004
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 1. Run the Flask Web Interface
```cmd
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

### 2. Run via Command Line (CLI) & Execute Generated Tests
```cmd
python cli.py --file samples/sample_math.py --module sample_math --framework unittest --run
```

### 3. Run Internal Verification Unit Tests
```cmd
python -m unittest discover -s tests -v
```
