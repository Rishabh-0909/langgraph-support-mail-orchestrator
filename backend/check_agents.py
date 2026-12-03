

from graph.agents import (
    generate_rag_queries,
    write_email,
    proofread_email,
)

sample_email = """
Subject: Laptop battery overheating

Hello Support Team,

I purchased your X200 laptop two weeks ago.
The battery gets extremely hot while charging.
Please let me know what I should do.

Regards,
John
"""


# 1. Test RAG query generation
print("\n--- RAG QUERY GENERATOR ---")

queries = generate_rag_queries(sample_email)

for query in queries.queries:
    print("-", query)


# 2. Test email writer
print("\n--- EMAIL WRITER ---")

draft = write_email(
    email=sample_email,
    context="""
    Product: X200 Laptop
    Battery safety: If the battery becomes unusually hot,
    stop charging and discontinue use.
    Contact the support team for further assistance.
    """
)

print("Subject:", draft.subject)
print("Body:", draft.body)


# 3. Test proofreader
print("\n--- EMAIL PROOFREADER ---")

review = proofread_email(
    email=sample_email,
    draft=f"Subject: {draft.subject}\n\n{draft.body}"
)

print("Approved:", review.approved)
print("Feedback:", review.feedback)
