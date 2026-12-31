"""Rebuild the clinic's categorized Chroma collection from documents/*.txt."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

from rag.categories import DOCUMENT_CATEGORIES  # noqa: E402
from rag.vector_store import client, get_collection  # noqa: E402


DOCUMENTS = (
    ("general.txt", "General", "general-v1"),
    ("appointments.txt", "Appointments", "appointments-v1"),
    ("laboratory.txt", "Laboratory", "laboratory-v1"),
    ("pharmacy.txt", "Pharmacy", "pharmacy-v1"),
    ("payments.txt", "Payments", "payments-v1"),
    ("insurance.txt", "Insurance", "insurance-v1"),
    ("patient_registration.txt", "Patient Registration", "patient-registration-v1"),
    ("complaints.txt", "Complaints", "complaints-v1"),
    (
        "facilities_and_accessibility.txt",
        "Facilities and Accessibility",
        "facilities-accessibility-v1",
    ),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rebuild the categorized clinic knowledge collection."
    )
    parser.add_argument(
        "--collection",
        default="greencare_categorized_v2",
        help="Chroma collection to rebuild (default: greencare_categorized_v2).",
    )
    parser.add_argument(
        "--clinic-id",
        type=int,
        default=101,
        help="Clinic ID stored in chunk metadata (default: 101).",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the named collection before rebuilding it.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    documents_dir = PROJECT_ROOT / "documents"

    missing_files = [
        filename for filename, _, _ in DOCUMENTS
        if not (documents_dir / filename).is_file()
    ]
    if missing_files:
        raise SystemExit(f"Missing categorized source files: {', '.join(missing_files)}")

    expected_categories = {category for _, category, _ in DOCUMENTS}
    if expected_categories != set(DOCUMENT_CATEGORIES):
        raise SystemExit("The ingestion mapping and DOCUMENT_CATEGORIES do not match.")

    collection_names = {collection.name for collection in client.list_collections()}
    if args.collection in collection_names:
        if not args.reset:
            raise SystemExit(
                f"Collection {args.collection!r} already exists. "
                "Pass --reset to replace its contents."
            )

    # Load the embedding model before deleting an existing collection, so a
    # model-loading failure cannot erase the current collection.
    from rag.ingestion import ingest_document

    if args.collection in collection_names:
        client.delete_collection(args.collection)

    print(f"Building collection {args.collection!r} for clinic {args.clinic_id}...")
    for filename, category, document_id in DOCUMENTS:
        relative_path = str(Path("documents") / filename)
        result = ingest_document(
            collection_name=args.collection,
            file_path=relative_path,
            clinic_id=args.clinic_id,
            document_id=document_id,
            category=category,
        )
        print(f"  {category}: {len(result['chunks'])} chunks from {relative_path}")

    collection = get_collection(args.collection)
    stored = collection.get(include=["metadatas"])
    stored_categories = {metadata.get("category") for metadata in stored["metadatas"]}
    if stored_categories != expected_categories:
        raise RuntimeError(
            f"Stored categories do not match expected categories: {stored_categories}"
        )

    expected_records = {
        (str(Path("documents") / filename), category, document_id)
        for filename, category, document_id in DOCUMENTS
    }
    stored_records = {
        (
            metadata.get("source"),
            metadata.get("category"),
            metadata.get("document_id"),
        )
        for metadata in stored["metadatas"]
    }
    if stored_records != expected_records:
        raise RuntimeError("Stored source, category, and document ID mapping is incorrect.")

    document_ids = {metadata.get("document_id") for metadata in stored["metadatas"]}
    if len(document_ids) != len(DOCUMENTS):
        raise RuntimeError("Stored document IDs are missing or not unique.")

    print(f"Rebuild complete: {collection.count()} chunks across {len(document_ids)} documents.")


if __name__ == "__main__":
    main()
