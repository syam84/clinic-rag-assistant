import pytest
from rag.question_classifier import classify_question
from types import SimpleNamespace

def test_question_classification_success(monkeypatch):
    def fake_create(*args, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='{"category": "Pharmacy"}'
                    )
                )
            ]
        )

    monkeypatch.setattr(
        "rag.question_classifier.client.chat.completions.create",
        fake_create
    )

    category = classify_question("What time does the pharmacy close?")
    assert category == "Pharmacy"

def test_question_classification_when_llm_returns_list(monkeypatch):
    def fake_create(*args, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='["Pharmacy"]'
                    )
                )
            ]
        )

    monkeypatch.setattr(
        "rag.question_classifier.client.chat.completions.create",
        fake_create
    )

    category = classify_question("What time does the pharmacy close?")
    assert category is None

def test_question_classification_when_llm_returns_wrong_category(monkeypatch):
    def fake_create(*args, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='{"category": "123"}'
                    )
                )
            ]
        )

    monkeypatch.setattr(
        "rag.question_classifier.client.chat.completions.create",
        fake_create
    )

    category = classify_question("What time does the pharmacy close?")
    assert category is None

def test_question_classification_when_llm_returns_no_category(monkeypatch):
    def fake_create(*args, **kwargs):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='{"category": null}'
                    )
                )
            ]
        )

    monkeypatch.setattr(
        "rag.question_classifier.client.chat.completions.create",
        fake_create
    )

    category = classify_question("What time does the pharmacy close?")
    assert category is None
