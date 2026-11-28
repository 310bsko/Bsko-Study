import glob
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

import config


def charger():
    pages = []

    for chemin in sorted(glob.glob(os.path.join(config.DOSSIER_DOCS, "*.pdf"))):
        morceaux = PyPDFLoader(chemin).load()

        for m in morceaux:
            m.metadata["source"] = os.path.basename(chemin)  # Nom propre pour les citations

        print(f"{os.path.basename(chemin)} : {len(morceaux)} pages")
        pages += morceaux

    return pages


def main():
    print("Chargement des PDF...")

    pages = [p for p in charger() if p.page_content.strip()]

    if not pages:
        raise SystemExit(
            "Aucun texte trouvé : vérifie docs/ (un PDF scanné n'a pas de texte)."
        )

    decoupeur = RecursiveCharacterTextSplitter(
        chunk_size=config.TAILLE_CHUNK,
        chunk_overlap=config.CHEVAUCHEMENT
    )

    chunks = decoupeur.split_documents(pages)

    print(f"{len(pages)} pages -> {len(chunks)} chunks")

    embeddings = OllamaEmbeddings(model=config.MODELE_EMB)

    # On repart de zéro pour éviter les doublons si on relance le script
    Chroma(
        collection_name=config.COLLECTION,
        embedding_function=embeddings,
        persist_directory=config.DOSSIER_DB
    ).delete_collection()

    Chroma.from_documents(
        chunks,
        embeddings,
        collection_name=config.COLLECTION,
        persist_directory=config.DOSSIER_DB
    )

    print("Index créé dans", config.DOSSIER_DB)


if __name__ == "__main__":
    main()
