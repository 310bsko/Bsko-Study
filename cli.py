from rag import repondre


print("Assistant de révision (q pour quitter)")

while True:
    question = input("\nQuestion : ").strip()

    if question.lower() in ("q", "quit", "exit"):
        break

    if not question:
        continue

    reponse, sources = repondre(question)

    print("\n" + reponse)
    print("\nSources :", ", ".join(sources))