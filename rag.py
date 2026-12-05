from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

import config
import identite


# ------------------------------------------------------------
# 1. Base vectorielle et moteur de recherche
# ------------------------------------------------------------

embeddings = OllamaEmbeddings(model=config.MODELE_EMB)

base = Chroma(
    collection_name=config.COLLECTION,
    embedding_function=embeddings,
    persist_directory=config.DOSSIER_DB
)

retriever = base.as_retriever(
    search_kwargs={"k": config.K}
)


# ------------------------------------------------------------
# 2. Modèles de langage
# ------------------------------------------------------------

llm = ChatOllama(
    model=config.MODELE_LLM,
    temperature=0
)  # Questions de cours

llm_discussion = ChatOllama(
    model=config.MODELE_LLM,
    temperature=0.4,
    num_predict=150
)  # Salutations et présentation


# ------------------------------------------------------------
# 3. Prompts
# ------------------------------------------------------------

PROMPT_COURS = ChatPromptTemplate.from_messages([
    (
        "system",
        identite.PROMPT_SYSTEME + "\n\n" + identite.REGLES_COURS
    ),
    (
        "human",
        "CONTEXTE :\n{contexte}\n\nQUESTION : {question}"
    ),
])


PROMPT_DISCUSSION = ChatPromptTemplate.from_messages([
    (
        "system",
        identite.PROMPT_SYSTEME + "\n\n" + identite.REGLES_DISCUSSION
    ),
    (
        "human",
        "{message}"
    ),
])


# ------------------------------------------------------------
# 4. Chaînes de traitement
# ------------------------------------------------------------

chaine_cours = PROMPT_COURS | llm | StrOutputParser()

chaine_discussion = PROMPT_DISCUSSION | llm_discussion | StrOutputParser()


# ------------------------------------------------------------
# 5. Fonctions utilitaires
# ------------------------------------------------------------

def etiquette(doc):
    return (
        f"{doc.metadata.get('source', '?')} "
        f"p.{doc.metadata.get('page', 0) + 1}"
    )


def formater(docs):
    return "\n\n".join(
        f"[{etiquette(d)}]\n{d.page_content}"
        for d in docs
    )


# ------------------------------------------------------------
# 6. Fonction principale
# ------------------------------------------------------------

def repondre(question):
    """Retourne (réponse, sources)."""

    genre, texte = identite.analyser(question)

    print("QUESTION :", question)
    print("GENRE DÉTECTÉ :", genre)

    # 1. Salutation, présentation ou question sur l'assistant
    # Pas de recherche documentaire et pas de sources.
    if genre == "discussion":
        reponse = chaine_discussion.invoke({
            "message": texte
        }) 
        return reponse, []

    # 2. Question de cours
    # Recherche dans les documents puis génération de la réponse.
    docs = retriever.invoke(texte)

    reponse = chaine_cours.invoke({
        "contexte": formater(docs),
        "question": texte
    })

    # Pas de sources si l'assistant ne connaît pas la réponse.
    if "Je ne sais pas" in reponse:
        return reponse, []

    return reponse, sorted({
        etiquette(d) for d in docs
    })