"""from rag.ingestion import ingest_document

ingest_result = ingest_document("greencare_no_overlap",file_path="documents/greencare_clinic_knowledge_base.txt",clinic_id=101,document_id='doc001',category="knowledgebase",chunk_size=100,overlap_sentences=0)
print("Inserted IDs:", ingest_result["ids"])
print("Number of chunks:", len(ingest_result["chunks"]))"""
from rag.assistant import answer_question
import json
from pathlib import Path
from groq import RateLimitError


test_cases = [
    {
        "id": 1,
        "question": "What are the clinic's weekday opening hours?",
        "expected_chunks": [1],
        "answerable": True,
        "reference_answer": (
            "The clinic is open Monday to Friday from "
            "8:30 AM to 6:00 PM."
        )
    },
    {
        "id": 2,
        "question": "How can I book an appointment?",
        "expected_chunks": [2],
        "answerable": True,
        "reference_answer": (
            "Patients can book an appointment by calling reception "
            "or visiting the reception desk during opening hours. "
            "They should provide their name, contact number, preferred "
            "date and preferred consultation type. The appointment is "
            "confirmed only when reception provides a confirmation reference."
        )
    },
    {
        "id": 3,
        "question": "How early should I arrive for my appointment?",
        "expected_chunks": [6],
        "answerable": True,
        "reference_answer": (
            "Patients should arrive 15 minutes before their scheduled "
            "appointment. New patients may need additional time for registration."
        )
    },
    {
        "id": 4,
        "question": "How many hours should I fast before a blood test?",
        "expected_chunks": [8],
        "answerable": True,
        "reference_answer": (
            "When fasting is required, the usual instruction is 8 to 12 hours. "
            "The duration may vary depending on the test, so patients should "
            "follow the specific instructions provided by the clinician or laboratory."
        )
    },
    {
        "id": 5,
        "question": "What payment methods does the clinic accept?",
        "expected_chunks": [17],
        "answerable": True,
        "reference_answer": (
            "The clinic accepts cash, debit cards and major credit cards. "
            "It does not accept personal cheques."
        )
    },
    {
        "id": 6,
        "question": "Can I visit without booking in advance?",
        "expected_chunks": [3],
        "answerable": True,
        "reference_answer": (
            "Yes. Walk-in patients can register at reception without "
            "an appointment. They are seen according to clinician "
            "availability and queue order. Patients with appointments "
            "are generally prioritised."
        )
    },
    {
        "id": 7,
        "question": "What should I do if I need to postpone my appointment?",
        "expected_chunks": [4],
        "answerable": True,
        "reference_answer": (
            "Patients should contact reception by phone or in person. "
            "They should provide their existing appointment date, "
            "confirmation reference if available, and preferred replacement "
            "date. The new appointment is confirmed only after reception "
            "issues an updated confirmation reference."
        )
    },
    {
        "id": 8,
        "question": "Can I drink water while fasting?",
        "expected_chunks": [8],
        "answerable": True,
        "reference_answer": (
            "Water is generally permitted during fasting unless the clinician "
            "or laboratory has provided different instructions. The clinic "
            "document does not specify a universal water quantity."
        )
    },
    {
        "id": 9,
        "question": "How do I find out whether my lab report is ready?",
        "expected_chunks": [13],
        "answerable": True,
        "reference_answer": (
            "Patients should call reception at 000-555-0142 and ask for "
            "the enquiry to be directed to the laboratory team. They should "
            "provide their clinic reference number and the date the sample "
            "was collected. Report contents are not disclosed over an "
            "unverified call."
        )
    },
    {
        "id": 10,
        "question": "How far in advance should I request a prescription refill?",
        "expected_chunks": [16],
        "answerable": True,
        "reference_answer": (
            "Patients should contact the pharmacy counter at least "
            "2 working days before they expect to need the medication."
        )
    },
    {
        "id": 11,
        "question": "What should I bring when registering as a new patient?",
        "expected_chunks": [7],
        "answerable": True,
        "reference_answer": (
            "New patients should bring valid photo identification and "
            "provide their full name, date of birth, contact number "
            "and current address."
        )
    },
    {
        "id": 12,
        "question": "How can I cancel an appointment and how much notice is required?",
        "expected_chunks": [5],
        "answerable": True,
        "reference_answer": (
            "Patients can cancel by calling reception at 000-555-0142 "
            "or visiting the reception desk. They should provide their "
            "name and appointment details. At least 4 hours' notice is "
            "required. If that is not possible, they should still contact "
            "the clinic as soon as possible. Reception provides a "
            "cancellation reference."
        )
    },
    {
        "id": 13,
        "question": "What should I do if I feel unwell before a fasting blood test?",
        "expected_chunks": [10],
        "answerable": True,
        "reference_answer": (
            "Patients should contact the clinic before travelling for the "
            "test. During opening hours, they can call reception and ask "
            "for the laboratory team to return their call. Reception will "
            "pass on the message but does not provide a clinical assessment. "
            "For urgent situations, they should use the appropriate local "
            "emergency service."
        )
    },
    {
        "id": 14,
        "question": "What documents are needed to collect a laboratory report?",
        "expected_chunks": [12],
        "answerable": True,
        "reference_answer": (
            "Patients collecting a printed laboratory report should bring "
            "their clinic reference number and photo identification. "
            "A family member collecting the report on someone else's behalf "
            "must first confirm the identity-verification requirements "
            "with reception."
        )
    },
    {
        "id": 15,
        "question": "What are the pharmacy's opening hours on Saturdays?",
        "expected_chunks": [14],
        "answerable": True,
        "reference_answer": (
            "The pharmacy is open on Saturdays from 9:00 AM to 12:30 PM."
        )
    },
    {
        "id": 16,
        "question": "Can reception confirm whether a medicine is in stock?",
        "expected_chunks": [15],
        "answerable": True,
        "reference_answer": (
            "No. Reception staff cannot confirm medicine availability. "
            "Pharmacy staff check prescription items and advise whether "
            "they are available."
        )
    },
    {
        "id": 17,
        "question": "Does the clinic automatically book follow-up appointments?",
        "expected_chunks": [19],
        "answerable": True,
        "reference_answer": (
            "No. Patients should contact reception to book a recommended "
            "follow-up appointment. The clinic does not automatically "
            "create a follow-up booking unless reception confirms it."
        )
    },
    {
        "id": 18,
        "question": "Can I collect a report using only my name?",
        "expected_chunks": [12],
        "answerable": True,
        "reference_answer": (
            "No. Reports are not handed out solely on the basis of a name. "
            "Patients must bring their clinic reference number and "
            "photo identification."
        )
    },
    {
        "id": 19,
        "question": "Can I submit a complaint by telephone?",
        "expected_chunks": [22],
        "answerable": True,
        "reference_answer": (
            "Yes. Patients can call 000-555-0142 and ask for the clinic "
            "manager. They should describe the issue, the date it occurred "
            "and the service area involved."
        )
    },
    {
        "id": 20,
        "question": "Is the clinic open on Sundays?",
        "expected_chunks": [1],
        "answerable": True,
        "reference_answer": (
            "No. The clinic is closed on Sundays and on its published "
            "public holidays."
        )
    },
    {
        "id": 21,
        "question": "What is the consultation fee?",
        "expected_chunks": [],
        "answerable": False,
        "reference_answer": (
            "The available clinic documents do not provide enough "
            "information to answer this question."
        )
    },
    {
        "id": 22,
        "question": "Does the clinic provide home blood collection?",
        "expected_chunks": [],
        "answerable": False,
        "reference_answer": (
            "The available clinic documents do not provide enough "
            "information to answer this question."
        )
    },
    {
        "id": 23,
        "question": "What is the exact waiting time for a walk-in patient?",
        "expected_chunks": [],
        "answerable": False,
        "reference_answer": (
            "The exact waiting time is not specified. Reception can provide "
            "an estimate when the patient checks in, but it is not guaranteed."
        )
    },
    {
        "id": 24,
        "question": "Which doctor is available tomorrow?",
        "expected_chunks": [],
        "answerable": False,
        "reference_answer": (
            "The available clinic documents do not provide enough "
            "information to answer this question."
        )
    },
    {
        "id": 25,
        "question": "Does the pharmacy deliver medicines to patients' homes?",
        "expected_chunks": [],
        "answerable": False,
        "reference_answer": (
            "The available clinic documents do not provide enough "
            "information to answer this question."
        )
    }
]
print("Total questions:", len(test_cases))
print(
    "Answerable questions:",
    sum(1 for case in test_cases if case["answerable"])
)
print(
    "Unanswerable questions:",
    sum(1 for case in test_cases if not case["answerable"])
)

RESULTS_FILE = Path("rag_evaluation_results.json")

if RESULTS_FILE.exists():
    with open(RESULTS_FILE, "r") as file:
        results = json.load(file)
else:
    results = []
collection_name = "greencare_overlap"

completed_ids = {item["id"] for item in results}

for case in test_cases:
    if case["id"] in completed_ids:
        print(f"Skipping question {case['id']} - already completed")
        continue
     
    try:
        response = answer_question(
            collection_name,
            case["question"],
            101
        )

        result = {
            "id": case["id"],
            "question": case["question"],
            "expected_chunks": case["expected_chunks"],
            "answerable": case["answerable"],
            "reference_answer": case["reference_answer"],
            "generated_answer": response["answer"],
            "sources": response["sources"]
        }

        results.append(result)

        with open(RESULTS_FILE, "w") as file:
            json.dump(results, file, indent=4)

        print(f"Completed question {case['id']}")

    except RateLimitError as error:
        print("Groq rate limit reached.")
        print(error)
        print("Progress saved. Run this script again later.")
        break
