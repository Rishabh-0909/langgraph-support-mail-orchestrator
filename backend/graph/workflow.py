
from langgraph.graph import StateGraph, START, END

from graph.state import EmailState

from graph.nodes import (
    classify_email_node,
    generate_rag_queries_node,
    retrieve_knowledge_node,
    write_email_node,
    proofread_email_node,
    human_review_node,
    skip_email_node,
    approved_email_node,
    route_after_classification,
    route_after_proofreading,
)


# Initialize the graph
workflow = StateGraph(EmailState)


# Register nodes
workflow.add_node("classify", classify_email_node)
workflow.add_node("generate_queries", generate_rag_queries_node)
workflow.add_node("retrieve_knowledge", retrieve_knowledge_node)
workflow.add_node("write_email", write_email_node)
workflow.add_node("proofread", proofread_email_node)
workflow.add_node("human_review", human_review_node)
workflow.add_node("skip_email", skip_email_node)
workflow.add_node("approved", approved_email_node)


# Starting point
workflow.add_edge(START, "classify")


# Classification routing
workflow.add_conditional_edges(
    "classify",
    route_after_classification,
    {
        "rag": "generate_queries",
        "writer": "write_email",
        "skip": "skip_email",
    },
)


# RAG pipeline
workflow.add_edge("generate_queries", "retrieve_knowledge")
workflow.add_edge("retrieve_knowledge", "write_email")


# Writing and proofreading loop
workflow.add_edge("write_email", "proofread")

workflow.add_conditional_edges(
    "proofread",
    route_after_proofreading,
    {
        "approved": "approved",
        "rewrite": "write_email",
        "human_review": "human_review",
    },
)


# Terminal nodes
workflow.add_edge("approved", END)
workflow.add_edge("human_review", END)
workflow.add_edge("skip_email", END)


# Compile the graph
email_graph = workflow.compile()
