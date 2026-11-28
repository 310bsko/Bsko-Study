from rag import retriever


TESTS = [
    # (question, mot-clé attendu dans l'un des chunks récupérés)
    ("Qu'est-ce qu'une clé primaire ?", "clé primaire"),
    ("À quoi sert une jointure ?", "jointure"),

    # Complète avec les questions de TES documents
]


ok = 0

for question, mot in TESTS:
    docs = retriever.invoke(question)

    trouve = any(
        mot.lower() in d.page_content.lower()
        for d in docs
    )

    ok += trouve

    print(("OK " if trouve else "RATE"), question)


print(
    f"\nRécupération : {ok}/{len(TESTS)} = {ok / len(TESTS):.0%}"
)