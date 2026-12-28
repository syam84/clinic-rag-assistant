DOCUMENT_CATEGORIES = [
    "General",
    "Appointments",
    "Laboratory",
    "Pharmacy",
    "Payments",
    "Insurance",
    "Patient Registration",
    "Complaints",
    "Facilities and Accessibility",
]

def is_valid_category(category: str) -> bool:
    return category in DOCUMENT_CATEGORIES

def normalize_category(category: str) -> str:
    category = category.strip().lower()

    if not any(cat.lower() == category for cat in DOCUMENT_CATEGORIES):
        raise ValueError("Mentioned Category is not Supported!!!")

    return category.title()