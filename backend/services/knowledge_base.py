
import os
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


load_dotenv()


# Persistent ChromaDB storage
CHROMA_PATH = Path(__file__).resolve().parents[1] / "chroma_db"

COLLECTION_NAME = "support_knowledge"


# Gemini embedding model
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)


# Text chunking configuration
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=80,
)


def get_vector_store(collection_name=COLLECTION_NAME):

    return Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH),
    )


def add_knowledge_documents(
    documents: list[dict],
    collection_name=COLLECTION_NAME,
):

    """
    Add company knowledge documents to ChromaDB.

    Each document must contain:
    - content: document text
    - source: document source/name

    Optional:
    - title: document title
    """

    chunks = []

    for item in documents:

        document = Document(
            page_content=item["content"],
            metadata={
                "source": item["source"],
                "title": item.get("title", item["source"]),
            },
        )

        split_documents = text_splitter.split_documents(
            [document]
        )

        chunks.extend(split_documents)

    if not chunks:
        return 0

    vector_store = get_vector_store(collection_name)

    ids = [str(uuid4()) for _ in chunks]

    vector_store.add_documents(
        documents=chunks,
        ids=ids,
    )

    return len(chunks)


def retrieve_documents(
    queries: list[str],
    collection_name=COLLECTION_NAME,
    k=3,
):

    """
    Retrieve relevant knowledge for multiple search queries.
    Remove duplicate chunks before returning the results.
    """

    vector_store = get_vector_store(collection_name)

    retrieved = []
    seen = set()

    for query in queries:

        results = vector_store.similarity_search(
            query,
            k=k,
        )

        for document in results:

            content = document.page_content

            if content not in seen:
                seen.add(content)
                retrieved.append(document)

    return retrieved


def format_retrieved_documents(documents: list[Document]):

    """
    Convert retrieved documents into context for the email writer.
    """

    if not documents:
        return "No relevant information found in the knowledge base."

    formatted = []

    for index, document in enumerate(documents, start=1):

        formatted.append(
            f"""
            Knowledge Source {index}
            Source: {document.metadata.get('source', 'Unknown')}
            Title: {document.metadata.get('title', 'Untitled')}

            Content:
            {document.page_content}
            """
        )

    return "\n\n".join(formatted)
