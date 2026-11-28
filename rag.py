import os

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

import config


embeddings = OllamaEmbeddings(model=config.MODELE_EMB)

base = Chroma(
    collection_name=config.COLLECTION,
    embedding_function=embeddings,
    persist_directory=config.DOSSIER_DB
)

retriever = base.as_retriever(search_kwargs={"k": config.K})

llm = ChatOllama(
    model=config.MODELE_LLM,
    temperature=0
)


PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "Tu es un assistant de révision. Réponds en français, UNIQUEMENT à partir du "
        "contexte fourni. Si l'information n'y figure pas, réponds exactement : "
        "« Je ne sais pas d'après les documents. » N'invente rien."
    ),
    (
        "human",
        "CONTEXTE :\n{contexte}\n\nQUESTION : {question}"
    ),
])


chaine = PROMPT | llm | StrOutputParser()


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


def repondre(question):
    docs = retriever.invoke(question)

    reponse = chaine.invoke({
        "contexte": formater(docs),
        "question": question
    })

    sources = sorted({
        etiquette(d) for d in docs
    })

    return reponse, sources