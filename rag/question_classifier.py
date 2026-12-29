import json
import re
from groq import Groq
from rag.categories import DOCUMENT_CATEGORIES, normalize_category

client = Groq()

SYSTEM_PROMPT = f"""
                    You are a question classification assistant for a clinic.

                    AVAILABLE CATEGORIES:
                    {DOCUMENT_CATEGORIES}

                    RULES:
                    1. The categories must be from {DOCUMENT_CATEGORIES} 
                    2. Return a category when the primary intent is clear.Return null when the primary intent genuinely cannot be determined.
                    3. Never invent your own Category. Always use the category list from {DOCUMENT_CATEGORIES}
                    4. Always return the category in JSON format like {{"category": "Pharmacy"}} without any extra information  
                    5. Classify based on the primary intent of the question, not merely the presence of keywords.

                    Category Explanations:
                    - General: Clinic-wide information and policies not covered by a more specific category: overall hours, contact details, emergencies, lost property, and general staffing questions.
                    - Facilities and Accessibility: physical access, accessible entrances, and mobility assistance.
                    - Appointments: Booking, walk-ins, changing or canceling appointments, check-in, follow-ups.
                    - Laboratory: Test preparation, fasting, test arrival, report collection and status.
                    - Pharmacy: Pharmacy hours, prescriptions, medicine availability and refills.
                    - Payments: Billing, accepted payment methods, charges and receipts.
                    - Insurance: Insurance coverage, claims and documents for reimbursement.
                    - Patient Registration: New-patient registration and updating registration details.
                    - Complaints: Feedback, complaints and how they’re handled.
                    
                    OUTPUT FORMAT:
                    {{"category": "Pharmacy"}}

                    If no suitable category can be identified:
                    {{"category": null}}

                    Return only valid JSON.
                    """
def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
    return json.loads(cleaned)

def classify_question(question: str) -> str | None:
    chat_completion = client.chat.completions.create(
        messages=[
                    {"role":"system","content":SYSTEM_PROMPT},
                    {"role": "user","content": question,}
                 ],
                 model="openai/gpt-oss-120b",
                 response_format={"type": "json_object"},
    )
    content = chat_completion.choices[0].message.content
    if not content:
        return None

    try:
        response_json = _extract_json(content)
    except json.JSONDecodeError:
        return None
    
    if not isinstance(response_json,dict):
        return None
    
    raw_category = response_json.get("category")
    if not isinstance(raw_category, str):
        return None

    try:
        return normalize_category(raw_category)
    except ValueError:
        return None
    