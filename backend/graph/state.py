

from typing import TypedDict, Optional, Literal


EmailCategory = Literal[
    "product_enquiry",
    "customer_complaint",
    "customer_feedback",
    "unrelated"
]


class EmailState(TypedDict):
    # Original email
    email_id: str
    sender: str
    recipient: str
    subject: str
    body: str

    # Classification
    category: Optional[EmailCategory]
    priority: Optional[str]
    sentiment: Optional[str]
    reasoning: Optional[str]

    # RAG
    rag_queries: Optional[list[str]]
    retrieved_documents: Optional[str]

    # Generated response
    draft_subject: Optional[str]
    generated_email: Optional[str]

    # Writer and proofreader
    writer_messages: Optional[list[str]]
    proofreader_feedback: Optional[str]
    sendable: Optional[bool]

    # Retry management
    trials: int

    # Human approval
    requires_human_review: Optional[bool]

    knowledge_collection: Optional[str]
