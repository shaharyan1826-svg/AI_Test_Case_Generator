"""Sample Python module for AI Test Case Generator demonstration."""


def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


def divide(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def find_max(numbers: list):
    """Find maximum in a list."""
    if not numbers:
        return None
    return max(numbers)


def format_name(first_name: str, last_name: str) -> str:
    """Format a full name."""
    return f"{first_name} {last_name}"


def calculate_discount(price: float, discount_percent: float) -> float:
    """Calculate discounted price."""
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("Discount must be between 0 and 100")
    return price * (1 - discount_percent / 100)
