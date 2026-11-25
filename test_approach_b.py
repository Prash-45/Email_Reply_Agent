from reply_generator import generate_reply

test_email = {
    "sender": "test@example.com",
    "subject": "Tell me about your AI project",
    "body": """
    Can you explain your Gmail Reply Agent?
    What technologies are you using, and how are
    RAG and MCP integrated into its architecture?
    """
}

reply = generate_reply(test_email)

print("\nGenerated Reply:")
print(reply)
