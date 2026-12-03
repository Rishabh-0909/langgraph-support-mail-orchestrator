
from enum import Enum
from pydantic import BaseModel, Field


class EmailCategory(str, Enum):
    PRODUCT_ENQUIRY = "product_enquiry"
    CUSTOMER_COMPLAINT = "customer_complaint"
    CUSTOMER_FEEDBACK = "customer_feedback"
    UNRELATED = "unrelated"


class CategorizeEmailOutput(BaseModel):
    category: EmailCategory
    priority: str = Field(
        description="Email priority: low, medium, or high"
    )
    sentiment: str = Field(
        description="Customer sentiment: positive, neutral, or negative"
    )
    reasoning: str = Field(
        description="Brief explanation for the classification"
    )


class RAGQueriesOutput(BaseModel):
    queries: list[str] = Field(
        description="Up to three focused search queries for the knowledge base"
    )


class WriterOutput(BaseModel):
    subject: str
    body: str = Field(
        description="Complete customer-facing email response"
    )


class ProofReaderOutput(BaseModel):
    approved: bool
    feedback: str = Field(
        description="Explain what is wrong or why the response is acceptable"
    )
