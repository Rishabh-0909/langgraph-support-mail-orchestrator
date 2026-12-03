
from uuid import uuid4

from graph.workflow import email_graph


def test_email(name, sender, subject, body, collection=None):

    initial_state = {
        "email_id": str(uuid4()),
        "sender": sender,
        "recipient": "support@company.com",
        "subject": subject,
        "body": body,

        "category": None,
        "priority": None,
        "sentiment": None,
        "reasoning": None,

        "rag_queries": None,
        "retrieved_documents": None,
        "knowledge_collection": collection,

        "draft_subject": None,
        "generated_email": None,

        "writer_messages": [],
        "proofreader_feedback": None,
        "sendable": None,

        "trials": 0,
        "requires_human_review": None,
    }

    print(f"\n{'=' * 55}")
    print(f"TEST: {name}")
    print("=" * 55)

    result = email_graph.invoke(initial_state)

    print("\nCATEGORY:", result.get("category"))
    print("PRIORITY:", result.get("priority"))
    print("SENTIMENT:", result.get("sentiment"))

    print("\nRAG QUERIES:", result.get("rag_queries"))

    print("\nDRAFT SUBJECT:", result.get("draft_subject"))
    print("DRAFT BODY:", result.get("generated_email"))

    print("\nPROOFREADER APPROVED:", result.get("sendable"))
    print("WRITING ATTEMPTS:", result.get("trials"))

    print(
        "HUMAN REVIEW REQUIRED:",
        result.get("requires_human_review")
    )

    print("\nPROOFREADER FEEDBACK:")
    print(result.get("proofreader_feedback"))
    print("\nRETRIEVED KNOWLEDGE:")
    print(result.get("retrieved_documents"))

    return result


# TEST 1: Product enquiry - should use RAG
product_result = test_email(
    name="PRODUCT ENQUIRY",
    sender="john@example.com",
    subject="X200 laptop specifications and charging",

    body="""
    Hello,

    I am considering purchasing the X200 laptop.
    Does it support USB-C charging?
    What are its RAM and storage specifications?

    Regards,
    John
    """,
    collection="test_support_knowledge",
)


# TEST 2: Customer complaint - should skip RAG
complaint_result = test_email(
    name="CUSTOMER COMPLAINT",
    sender="alice@example.com",
    subject="Delayed delivery",
    body="""
    My order was supposed to arrive three days ago,
    but I have not received it yet.
    Please help me with this issue.
    """,
)


# TEST 3: Unrelated email - should be skipped
unrelated_result = test_email(
    name="UNRELATED EMAIL",
    sender="person@example.com",
    subject="Job opportunity",
    body="""
    Hello, I am contacting you regarding a job opening
    at your company. Please find my resume attached.
    """,
)


print("\n\n========== WORKFLOW TEST SUMMARY ==========")

print(
    "Product enquiry:",
    product_result.get("category"),
    "| Attempts:",
    product_result.get("trials"),
)



print(
    "Customer complaint:",
    complaint_result.get("category"),
    "| Attempts:",
    complaint_result.get("trials"),
)

print(
    "Unrelated:",
    unrelated_result.get("category"),
    "| Attempts:",
    unrelated_result.get("trials"),
)
