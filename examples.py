"""Three hand-written examples: supported, unsupported, and in between."""

CASES = [
    {
        "name": "supported",
        "reference": "Customers may return unopened items within 30 days of delivery.",
        "answer": "Customers may return unopened items within 30 days of delivery.",
        "expected": "supported",
    },
    {
        "name": "unsupported",
        "reference": "Customers may return unopened items within 30 days of delivery.",
        "answer": "Customers receive free overnight delivery for all orders.",
        "expected": "unsupported",
    },
    {
        "name": "in between",
        "reference": "Customers may return unopened items within 30 days of delivery.",
        "answer": "Customers may return opened items within 90 days of delivery.",
        "expected": "partially_supported",
    },
]
