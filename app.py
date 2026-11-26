"""
AI Test Case Generator - Flask Web Application
Task ID: AI-SD-004 | Data Alcott Systems Internship
Author: Aryan Shah (Student Code: DAS013623)
"""

from flask import Flask, render_template, request, jsonify
from src.generator import TestCaseGenerator

app = Flask(__name__)
generator = TestCaseGenerator()

SAMPLE_LIBRARY = {
    "math_utils": """def add(a: int, b: int) -> int:
    '''Add two integers together.'''
    return a + b

def divide(a: float, b: float) -> float:
    '''Divide a by b with zero-division validation.'''
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

def calculate_discount(price: float, discount_percent: float) -> float:
    '''Calculate final price after applying percentage discount.'''
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("Discount must be between 0 and 100")
    return round(price * (1 - discount_percent / 100), 2)

def find_max(numbers: list):
    '''Return the maximum element from a list of numbers.'''
    if not numbers:
        return None
    return max(numbers)
""",
    "string_and_validation": """def format_full_name(first_name: str, last_name: str) -> str:
    '''Format first and last name cleanly.'''
    if not first_name or not last_name:
        raise ValueError("Both first and last names are required")
    return f"{first_name.strip().title()} {last_name.strip().title()}"

def is_valid_email(email: str) -> bool:
    '''Check if an email string has basic valid structure.'''
    if not isinstance(email, str) or "@" not in email:
        return False
    local, _, domain = email.partition("@")
    return bool(local) and "." in domain

def count_words(text: str) -> int:
    '''Count total words in a given text string.'''
    if not text or not text.strip():
        return 0
    return len(text.strip().split())
""",
    "api_and_mocking": """import requests

def fetch_user_profile(user_id: int) -> dict:
    '''Fetch user profile from external REST API.'''
    if user_id <= 0:
        raise ValueError("User ID must be positive")
    response = requests.get(f"https://api.example.com/users/{user_id}")
    return response.json()

def process_order_items(items: list, tax_rate: float = 0.18) -> dict:
    '''Calculate subtotal, tax, and grand total for order items.'''
    if not items:
        raise ValueError("Order items list cannot be empty")
    subtotal = sum(items)
    tax = round(subtotal * tax_rate, 2)
    return {"subtotal": subtotal, "tax": tax, "total": round(subtotal + tax, 2)}
"""
}


@app.route("/")
def index():
    return render_template("index.html", samples=list(SAMPLE_LIBRARY.keys()))


@app.route("/api/sample/<sample_name>", methods=["GET"])
def get_sample(sample_name):
    code = SAMPLE_LIBRARY.get(sample_name)
    if not code:
        return jsonify({"success": False, "error": "Sample not found"}), 404
    return jsonify({"success": True, "module_name": sample_name, "code": code})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(force=True)
    source_code = data.get("source_code", "")
    module_name = data.get("module_name", "my_module").strip() or "my_module"
    framework = data.get("framework", "unittest")
    run_execution = bool(data.get("run_execution", True))
    options = {
        "edge_cases": bool(data.get("edge_cases", True)),
        "boundary_tests": bool(data.get("boundary_tests", True)),
        "error_tests": bool(data.get("error_tests", True)),
        "parametrized": bool(data.get("parametrized", True)),
        "mock_tests": bool(data.get("mock_tests", True)),
    }

    result = generator.generate_tests(
        source_code=source_code,
        module_name=module_name,
        framework=framework,
        options=options,
        run_execution=run_execution
    )
    if result.get("success"):
        result["text_report"] = generator.generate_text_report(result)
    return jsonify(result)


@app.route("/api/history", methods=["GET"])
def api_history():
    return jsonify({"history": generator.generation_history})


if __name__ == "__main__":
    print("=" * 65)
    print("  AI Test Case Generator (Task ID: AI-SD-004)")
    print("  Developer: Aryan Shah | Student Code: DAS013623")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 65)
    app.run(host="127.0.0.1", port=5000, debug=True)
