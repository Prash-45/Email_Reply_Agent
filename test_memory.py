from memory_store import (
    add_memory,
    retrieve_memories,
    load_memories
)


# Add a memory
memory = add_memory(
    "I prefer concise and professional email replies.",
    category="communication"
)

print("Saved memory:")
print(memory)


# Retrieve relevant memory
results = retrieve_memories(
    "What email reply style should I use?"
)

print("\nRetrieved memories:")

for result in results:
    print(result)


# Check that memory exists on disk
print("\nTotal stored memories:", len(load_memories()))
