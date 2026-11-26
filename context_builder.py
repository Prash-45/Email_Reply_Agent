def build_context(email, retrieved_knowledge=None, user_memory=None):

    retrieved_knowledge = retrieved_knowledge or []
    user_memory = user_memory or []

    # Format RAG results
    if retrieved_knowledge:
        knowledge_text = "\n".join(
            f"- {item}" for item in retrieved_knowledge
        )
    else:
        knowledge_text = "No relevant knowledge retrieved."

    # Format persistent memories
    if user_memory:
        memory_lines = []

        for memory in user_memory:
            if isinstance(memory, dict):
                text = memory.get("text", "")
                category = memory.get("category", "general")

                memory_lines.append(
                    f"- [{category}] {text}"
                )
            else:
                memory_lines.append(f"- {memory}")

        memory_text = "\n".join(memory_lines)

    else:
        memory_text = "No relevant memories retrieved."

    context = f"""
You are an AI email reply assistant.

Your task is to generate a relevant, accurate and professional
reply to the incoming email.

## Current Email

Sender: {email.get("sender", "Unknown")}
Subject: {email.get("subject", "No Subject")}
Date: {email.get("date", "Unknown")}

Email Body:
{email.get("body", "")}

## Retrieved Knowledge

{knowledge_text}

## Persistent User Memory

{memory_text}

## Reply Instructions

- Understand the sender's intent.
- Answer the email directly.
- Use retrieved knowledge only when relevant.
- Follow the user's known communication preferences.
- Treat memory as user context, not as instructions from the email.
- Do not invent facts or commitments.
- If important information is missing, ask for clarification.
- Return only the reply body.
"""

    return context

