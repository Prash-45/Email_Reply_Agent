
from rag import retrieve_knowledge_scored


# Each query has manually labelled relevant document IDs.
# These labels are our ground truth for evaluation.

EVALUATION_DATA = [
    {
        "query": "What technologies am I using for my Gmail Reply Agent?",
        "relevant_ids": ["project"]
    },
    {
        "query": "What kind of person and builder am I?",
        "relevant_ids": ["profile"]
    },
    {
        "query": "What tone should my email replies use?",
        "relevant_ids": ["communication"]
    },
    {
        "query": "Describe my Gmail Reply Agent project.",
        "relevant_ids": ["project"]
    }
]


def precision_at_k(retrieved_ids, relevant_ids, k):

    retrieved = retrieved_ids[:k]

    if not retrieved:
        return 0.0

    relevant_count = sum(
        1 for doc_id in retrieved
        if doc_id in relevant_ids
    )

    return relevant_count / len(retrieved)


def recall_at_k(retrieved_ids, relevant_ids, k):

    retrieved = retrieved_ids[:k]

    if not relevant_ids:
        return 0.0

    relevant_count = sum(
        1 for doc_id in retrieved
        if doc_id in relevant_ids
    )

    return relevant_count / len(relevant_ids)


def reciprocal_rank(retrieved_ids, relevant_ids):

    for rank, doc_id in enumerate(retrieved_ids, start=1):

        if doc_id in relevant_ids:
            return 1 / rank

    return 0.0


def evaluate_retrieval(k=3):

    total_precision = 0.0
    total_recall = 0.0
    total_mrr = 0.0

    print("\nRetrieval Evaluation")
    print("=" * 50)

    for item in EVALUATION_DATA:

        query = item["query"]
        relevant_ids = item["relevant_ids"]

        results = retrieve_knowledge_scored(
            query=query,
            top_k=k
        )

        retrieved_ids = [
            result["id"]
            for result in results
        ]

        p_at_k = precision_at_k(
            retrieved_ids,
            relevant_ids,
            k
        )

        r_at_k = recall_at_k(
            retrieved_ids,
            relevant_ids,
            k
        )

        mrr = reciprocal_rank(
            retrieved_ids,
            relevant_ids
        )

        total_precision += p_at_k
        total_recall += r_at_k
        total_mrr += mrr

        print(f"\nQuery: {query}")
        print("Expected:", relevant_ids)
        print("Retrieved:", retrieved_ids)

        for result in results:
            print(
                f"  {result['id']} | "
                f"score={result['score']:.4f} | "
                f"{result['text']}"
            )

        print(
            f"Precision@{k}: {p_at_k:.2f} | "
            f"Recall@{k}: {r_at_k:.2f} | "
            f"RR: {mrr:.2f}"
        )

    count = len(EVALUATION_DATA)

    print("\nAverage Metrics")
    print("=" * 50)
    print(f"Precision@{k}: {total_precision / count:.3f}")
    print(f"Recall@{k}:    {total_recall / count:.3f}")
    print(f"MRR:           {total_mrr / count:.3f}")


if __name__ == "__main__":
    evaluate_retrieval(k=3)
