# 🎓 BSKO Study

Assistant de révision qui répond aux questions **à partir de tes propres documents de cours** (PDF), en citant les pages utilisées. Projet d'apprentissage des architectures **RAG** (Retrieval-Augmented Generation).

![alt text](image.png)(docs/capture.png)

## Fonctionnalités

- Questions en français sur des PDF de cours
- Réponses fondées sur les documents, avec **sources** (fichier et page)
- Réponse « Je ne sais pas d'après les documents » quand l'information est absente
- Interface web (Streamlit) adaptée à l'ordinateur et au téléphone
- Export de la conversation en Markdown

## Comment ça marche

```
PDF --> découpage en chunks --> embeddings --> base vectorielle (ChromaDB)
                                                        |
Question --> embedding --> recherche des passages proches
                                                        |
                          passages + question --> LLM --> réponse + sources
```

| Brique | Outil |
|---|---|
| Chargement des PDF | PyPDF (LangChain) |
| Découpage | RecursiveCharacterTextSplitter |
| Embeddings | `nomic-embed-text` via Ollama |
| Base vectorielle | ChromaDB |
| LLM | Ollama (local), configurable dans `config.py` |
| Orchestration | LangChain |
| Interface | Streamlit |

## Installation

Prérequis : Python 3.10+ et [Ollama](https://ollama.com).

```bash
git clone https://github.com/310bsko/assistant-cours.git
cd assistant-cours
python -m venv venv
venv\Scripts\activate          # macOS/Linux : source venv/bin/activate
pip install -r requirements.txt

ollama pull nomic-embed-text
ollama pull qwen2.5:7b
```

## Utilisation

1. Place tes PDF dans le dossier `docs/`.
2. Indexe-les : `python ingest.py`
3. Lance l'interface : `streamlit run app.py`

Version terminal : `python cli.py`

## Structure

```
config.py       réglages (modèles, taille des chunks, nombre de passages)
ingest.py       indexation des PDF
rag.py          recherche + génération
app.py          interface Streamlit
cli.py          interface terminal
evaluation.py   mesure de la qualité de la recherche
```

## Limites connues

- La qualité dépend de l'extraction du texte des PDF (les PDF scannés ne sont pas supportés).
- Les « Sources » listent les passages consultés, pas uniquement ceux utilisés dans la réponse.
- Avec un LLM local sur un PC sans carte graphique, les réponses prennent de longues secondes.

## Pistes d'amélioration

- [ ] LLM hébergé (API) pour des réponses rapides
- [ ] Recherche hybride (mots-clés + vecteurs) et reranking
- [ ] Historique de conversation pris en compte dans la recherche
- [ ] Évaluation automatique des réponses
- [ ] Déploiement en ligne

## Remarque sur les documents

Les PDF de cours ne sont **pas** publiés dans ce dépôt : ajoute les tiens dans `docs/`.