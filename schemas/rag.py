from pydantic import BaseModel, Field

class RAGQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)

class RAGSource(BaseModel):
    document_id: str
    source: str 
    chunk_index: int
    chunk: str
    distance: float

class RAGAnswerResponse(BaseModel):
    answer: str
    sources: list[RAGSource]
