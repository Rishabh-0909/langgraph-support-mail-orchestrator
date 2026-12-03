
from services.knowledge_base import add_knowledge_documents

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

count = add_knowledge_documents(documents)

print(f"Knowledge base initialized. Chunks added: {count}")
