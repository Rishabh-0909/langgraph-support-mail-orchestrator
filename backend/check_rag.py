
from services.knowledge_base import (
    add_knowledge_documents,
    retrieve_documents,
    format_retrieved_documents,
)

# Isolated test collection so test data doesn't enter
# the actual company knowledge collection.
TEST_COLLECTION = "test_support_knowledge"

documents = [
    {
        "source": "X200_Support_Manual",
        "title": "X200 Battery Safety",
        "content": """
        The X200 laptop uses a rechargeable lithium-ion battery.

        If the battery becomes unusually hot during charging,
        stop charging and discontinue use of the laptop.

        Allow the device to cool down in a safe location.
        Contact the customer support team for further assistance.

        Do not attempt to open or remove the battery yourself.
        """
    },
    {
        "source": "X200_Product_Guide",
        "title": "X200 Product Specifications",
        "content": """
        The X200 laptop features a 15.6-inch display,
        16 GB RAM, and a 512 GB SSD.

        It supports USB-C charging and Wi-Fi connectivity.
        """
    }
]


# Add documents
count = add_knowledge_documents(
    documents,
    collection_name=TEST_COLLECTION
)

print("Chunks added:", count)


# Retrieve relevant knowledge
queries = [
    "What should a customer do if the X200 battery overheats?"
]

results = retrieve_documents(
    queries,
    collection_name=TEST_COLLECTION,
    k=3,
)

print("\n--- RETRIEVED KNOWLEDGE ---")
print(format_retrieved_documents(results))
