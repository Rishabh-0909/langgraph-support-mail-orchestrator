from services.knowledge_base import (
    retrieve_documents,
    format_retrieved_documents,
)

from graph.state import EmailState

from graph.agents import (
    classify_email,
    generate_rag_queries,
    write_email,
    proofread_email,
)


MAX_RETRIES = 3


# 1. Classify the incoming email
def classify_email_node(state: EmailState):

    email_content = f"""
    Sender: {state['sender']}
    Recipient: {state['recipient']}
    Subject: {state['subject']}
    Body: {state['body']}
    """

    result = classify_email(email_content)

    return {
        "category": result.category.value,
        "priority": result.priority,
        "sentiment": result.sentiment,
        "reasoning": result.reasoning,
    }


# 2. Generate RAG queries for product enquiries
def generate_rag_queries_node(state: EmailState):

    email_content = f"""
    Subject: {state['subject']}
    Body: {state['body']}
    """

    result = generate_rag_queries(email_content)

    return {
        "rag_queries": result.queries
    }


# 3. Retrieve relevant information from ChromaDB

def retrieve_knowledge_node(state: EmailState):

    queries = state.get("rag_queries") or []

    documents = retrieve_documents(
        queries=queries,
       collection_name=state.get("knowledge_collection") or "support_knowledge",
        
        k=3,
    )

    context = format_retrieved_documents(documents)

    return {
        "retrieved_documents": context
    }




# 3. Generate the customer response
def write_email_node(state: EmailState):

    email_content = f"""
    Subject: {state['subject']}
    Body: {state['body']}
    """

    context = (
        state.get("retrieved_documents")
        or "No verified knowledge base information available."
    )

    feedback = (
        state.get("proofreader_feedback")
        or "No previous draft."
    )

    result = write_email(
        email=email_content,
        context=context,
        feedback=feedback,
    )

    previous_messages = state.get("writer_messages") or []

    return {
        "draft_subject": result.subject,
        "generated_email": result.body,
        "writer_messages": previous_messages + [result.body],
        "trials": state.get("trials", 0) + 1,
    }


# 4. Review the generated response
def proofread_email_node(state: EmailState):

    email_content = f"""
    Subject: {state['subject']}
    Body: {state['body']}
    """

    draft = f"""
    Subject: {state['draft_subject']}
    Body: {state['generated_email']}
    """

    context = (
    state.get("retrieved_documents")
    or "No verified knowledge base information available."
)

    result = proofread_email(
        email=email_content,
        draft=draft,
        context=context,
    )

    return {
        "sendable": result.approved,
        "proofreader_feedback": result.feedback,
    }


# 5. Decide where the workflow goes after classification
def route_after_classification(state: EmailState):

    category = state["category"]

    if category == "unrelated":
        return "skip"

    if category == "product_enquiry":
        return "rag"

    return "writer"


# 6. Decide whether to rewrite or proceed
def route_after_proofreading(state: EmailState):

    if state.get("sendable"):
        return "approved"

    if state.get("trials", 0) < MAX_RETRIES:
        return "rewrite"

    return "human_review"


# 7. Mark the email for human review
def human_review_node(state: EmailState):

    return {
        "requires_human_review": True
    }


# 8. Mark unrelated emails
def skip_email_node(state: EmailState):

    return {
        "requires_human_review": False,
        "sendable": False,
    }


# 9. Mark approved drafts for human approval
def approved_email_node(state: EmailState):

    return {
        "requires_human_review": True
    }
