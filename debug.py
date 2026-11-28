import sys
from rag import base, retriever

question = " ".join(sys.argv[1:]) or "Quelles sont les étapes d'un pipeline ETL ?"

print("=== Recherche de l'assistant (MMR) ===")
for d in retriever.invoke(question):
    print("p.", d.metadata.get("page", 0) + 1, "|", d.page_content[:200].replace("\n", " "))
    print("-----")

print("\n=== Recherche classique, avec distances ===")
for d, score in base.similarity_search_with_score(question, k=5):
    print(round(score, 3), "p.", d.metadata.get("page", 0) + 1, "|", d.page_content[:200].replace("\n", " "))
    print("-----")