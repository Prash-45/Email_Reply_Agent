import json
import ollama

from prompts import SYSTEM_PROMPT
from context_builder import build_context
from rag_mcp_client import search_knowledge_base_sync
from memory_store import retrieve_memories

MODEL_NAME = "qwen3:8b"


def decide_retrieval(email):

    subject = email.get("subject", "")
    body = email.get("body", "")

    decision_prompt = f"""
You are deciding whether an email reply needs information
from the user's personal knowledge base.

Retrieve knowledge when the email asks about:
- The user's projects
- Technical skills or experience
- Personal facts or preferences
- Specific information not present in the email

Do not retrieve for simple greetings, thanks,
acknowledgements, or replies answerable from the email.

Return ONLY valid JSON in this format:
{{
    "needs_retrieval": true,
    "query": "short focused search query"
}}

If retrieval is unnecessary, return:
{{
    "needs_retrieval": false,
    "query": ""
}}

Email subject:
{subject}

Email body:
{body}
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": decision_prompt
            }
        ],
        format="json"
    )

    decision_text = response["message"]["content"]

    try:
        decision = json.loads(decision_text)
    except json.JSONDecodeError:
        # Safe fallback: retrieve if the decision is malformed
        decision = {
            "needs_retrieval": True,
            "query": subject + "\n" + body
        }

    return decision


def generate_reply(email):

    # 1. Ask Qwen3 whether RAG is needed
    decision = decide_retrieval(email)

    retrieved_knowledge = []

    print("\nRetrieval Decision:")
    print(decision)

    # 2. If Qwen3 decides to retrieve, call MCP
    if decision.get("needs_retrieval", False):

        query = decision.get("query", "").strip()

        if not query:
            query = (
                email.get("subject", "")
                + "\n"
                + email.get("body", "")
            )

        print("\nQwen3 decided to use MCP retrieval.")
        print("Search query:", query)

        retrieved_knowledge = search_knowledge_base_sync(
            query=query,
            top_k=3
        )

        print("\nRetrieved Knowledge:")
        for item in retrieved_knowledge:
            print("-", item)

            # Build a query from the incoming email
            memory_query = (
                email.get("subject", "")
                + "\n"
                + email.get("body", "")
            )
        
            # Retrieve relevant persistent memories
            user_memory = retrieve_memories(
                query=memory_query,
                top_k=3
            )
        
            print("\nRetrieved Persistent Memories:")
            for memory in user_memory:
                print("-", memory.get("text", ""))

    else:
        print("\nQwen3 decided retrieval is unnecessary.")


    
    # 3. Assemble email and retrieved knowledge
    context = build_context(
        email=email,
        retrieved_knowledge=retrieved_knowledge,
        user_memory=user_memory
    )

    # 4. Generate the final reply
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": context
            }
        ]
    )

    return response["message"]["content"]
