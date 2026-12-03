
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from graph.schemas import (
    CategorizeEmailOutput,
    RAGQueriesOutput,
    WriterOutput,
    ProofReaderOutput,
)

from graph.prompts import (
    CLASSIFICATION_PROMPT,
    RAG_QUERY_PROMPT,
    EMAIL_WRITER_PROMPT,
    PROOFREADER_PROMPT,
)


# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from your .env file")


# Initialize the Groq LLM
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    api_key=GROQ_API_KEY,
)


# 1. Email Classification Agent
classifier = (
    ChatPromptTemplate.from_template(CLASSIFICATION_PROMPT)
    | llm.with_structured_output(CategorizeEmailOutput)
)


# 2. RAG Query Generation Agent
rag_query_generator = (
    ChatPromptTemplate.from_template(RAG_QUERY_PROMPT)
    | llm.with_structured_output(
        RAGQueriesOutput,
        method="json_mode"
    )
)


# 3. Email Writer Agent
email_writer = (
    ChatPromptTemplate.from_template(EMAIL_WRITER_PROMPT)
    | llm.with_structured_output(WriterOutput)
)


# 4. Email Proofreader Agent
email_proofreader = (
    ChatPromptTemplate.from_template(PROOFREADER_PROMPT)
    | llm.with_structured_output(ProofReaderOutput)
)


# Functions to invoke individual agents

def classify_email(email: str) -> CategorizeEmailOutput:
    return classifier.invoke({"email": email})


def generate_rag_queries(email: str) -> RAGQueriesOutput:
    return rag_query_generator.invoke({"email": email})


def write_email(
    email: str,
    context: str = "No knowledge base information available.",
    feedback: str = "No previous draft.",
) -> WriterOutput:
    return email_writer.invoke({
        "email": email,
        "context": context,
        "feedback": feedback,
    })



def proofread_email(
    email: str,
    draft: str,
    context: str = "No verified knowledge base information available.",
) -> ProofReaderOutput:
    return email_proofreader.invoke({
        "email": email,
        "draft": draft,
        "context": context,
    })
