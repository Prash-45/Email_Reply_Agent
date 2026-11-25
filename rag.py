import json
import math
import ollama
from pathlib import Path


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

def retrieve_knowledge_scored(query, top_k=3):

    knowledge_path = Path(__file__).with_name("knowledge_base.json")

    with open(knowledge_path, "r", encoding="utf-8") as file:
        documents = json.load(file)

    query_embedding = get_embedding(query)

    scored_documents = []

    for document in documents:

        document_embedding = get_embedding(document["text"])

        score = cosine_similarity(
            query_embedding,
            document_embedding
        )

        scored_documents.append({
            "id": document["id"],
            "text": document["text"],
            "score": score
        })

    scored_documents.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_documents[:top_k]


def retrieve_knowledge(query, top_k=3):

    results = retrieve_knowledge_scored(query, top_k)

    return [
        item["text"]
        for item in results
    ]

