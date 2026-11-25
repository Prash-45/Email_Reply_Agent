import json
import re
import uuid

from datetime import datetime, timezone
from pathlib import Path


MEMORY_PATH = Path(__file__).with_name("memory.json")


def load_memories():

    if not MEMORY_PATH.exists():
        return []

    with open(MEMORY_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def save_memories(memories):

    with open(MEMORY_PATH, "w", encoding="utf-8") as file:
        json.dump(
            memories,
            file,
            indent=4,
            ensure_ascii=False
        )


def add_memory(text, category="general"):

    memories = load_memories()

    memory = {
        "id": str(uuid.uuid4()),
        "text": text,
        "category": category,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }

    memories.append(memory)

    save_memories(memories)

    return memory


def update_memory(memory_id, new_text, new_category=None):

    memories = load_memories()

    for memory in memories:

        if memory["id"] == memory_id:

            memory["text"] = new_text

            if new_category is not None:
                memory["category"] = new_category

            memory["updated_at"] = datetime.now(
                timezone.utc
            ).isoformat()

            save_memories(memories)

            return memory

    return None


def delete_memory(memory_id):

    memories = load_memories()

    updated_memories = [
        memory
        for memory in memories
        if memory["id"] != memory_id
    ]

    if len(updated_memories) == len(memories):
        return False

    save_memories(updated_memories)

    return True


def retrieve_memories(query, top_k=3):

    memories = load_memories()

    query_words = set(
        re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
    )

    scored_memories = []

    for memory in memories:

        memory_words = set(
            re.findall(
                r"\b[a-zA-Z0-9]+\b",
                memory["text"].lower()
            )
        )

        overlap = query_words.intersection(memory_words)

        if not overlap:
            continue

        score = len(overlap) / max(len(query_words), 1)

        scored_memories.append({
            "id": memory["id"],
            "text": memory["text"],
            "category": memory["category"],
            "score": score
        })

    scored_memories.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_memories[:top_k]
