import json
import math
import ollama


EMBED_MODEL = "nomic-embed-text"


def get_embedding(text):

    response = ollama.embed(
        model=EMBED_MODEL,
        input=text
    )

    return response["embeddings"][0]


def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def retrieve_knowledge(query, top_k=3):

    with open("knowledge_base.json", "r", encoding="utf-8") as file:
        documents = json.load(file)

    query_embedding = get_embedding(query)

    scored_documents = []

    for document in documents:

        document_embedding = get_embedding(
            document["text"]
        )

        score = cosine_similarity(
            query_embedding,
            document_embedding
        )

        scored_documents.append(
            (score, document["text"])
        )

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        text
        for score, text in scored_documents[:top_k]
    ]
