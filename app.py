import glob
import html
import json
import os
import re
import time

import streamlit as st
import streamlit.components.v1 as components

import config
from rag import repondre

# ------------------------------------------------------------------ identité
BRAND_A = "Bsko"
BRAND_B = "Study"
TITRE = "Pose ta question, je cherche dans tes cours."
SOUS_TITRE = (
    "Chaque réponse cite les pages utilisées. "
    "Si l'information n'est pas dans tes PDF, je te le dis."
)
EXEMPLES = [
    "Quelles sont les étapes d'un pipeline ETL ?",
    "C'est quoi la couche bronze ?",
    "Explique-moi Hadoop simplement.",
    "Donne-moi 3 questions de révision sur l'ETL.",
]

st.set_page_config(
    page_title=f"{BRAND_A} {BRAND_B}",
    page_icon=":material/edit_note:",
    layout="centered",
    initial_sidebar_state="auto",
)


# --------------------------------------------------------------------- logo
def logo(taille=32):
    """Une page de cahier : marge rouge, lignes, passage surligné."""
    return (
        f'<svg width="{taille}" height="{taille}" viewBox="0 0 32 32" role="img" '
        f'aria-label="Logo {BRAND_A} {BRAND_B}">'
        '<rect x="3.5" y="2.5" width="25" height="27" rx="2.5" fill="#fff" stroke="#2F46C8" stroke-width="1.6"/>'
        '<rect x="12.6" y="12.6" width="14" height="4.8" rx="1" fill="#FFE66B"/>'
        '<path d="M14 10h11M14 15h11M14 20h8" stroke="#2F46C8" stroke-width="1.3" '
        'stroke-linecap="round" opacity=".6"/>'
        '<path d="M10 3.4v25.2" stroke="#D8334A" stroke-width="1.4"/>'
        "</svg>"
    )


def marque(taille=32):
    return (
        f'<div class="brand" translate="no">{logo(taille)}'
        f'<span class="wm"><b>{BRAND_A}</b><span>{BRAND_B}</span></span></div>'
    )


# -------------------------------------------------------------------- style
st.markdown(
    "<style>@import url('https://fonts.googleapis.com/css2?"
    "family=Bricolage+Grotesque:opsz,wght@12..96,400..800"
    "&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700&display=swap');</style>",
    unsafe_allow_html=True,
)
st.markdown(
    """
<style>
:root {
  --papier: #FAFBFF; --encre: #1B2347; --muted: #5B6488;
  --stylo: #2F46C8; --stylo-fonce: #2236A6;
  --marge: #D8334A; --erreur: #A8213A; --surligneur: #FFE66B;
  --trait: rgba(60,80,200,.22); --trame-h: rgba(60,80,200,.10); --trame-v: rgba(60,80,200,.05);
  --titre: 'Bricolage Grotesque', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --texte: 'Literata', Georgia, 'Times New Roman', serif;
  --mono: ui-monospace, 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
  --pas: 32px;
}
::selection { background: var(--surligneur); color: var(--encre); }

/* Page quadrillée */
.stApp {
  background-color: var(--papier);
  background-image:
    linear-gradient(var(--trame-h) 1px, transparent 1px),
    linear-gradient(90deg, var(--trame-v) 1px, transparent 1px);
  background-size: 100% var(--pas), var(--pas) 100%;
  color: var(--encre); font-family: var(--titre);
}
footer, [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* Colonne de lecture. Pas de hauteur minimale : elle faisait défiler la page de façon erratique.
   La marge rouge est fixée à la fenêtre, donc indépendante de la hauteur du contenu.
   Un espace en fin de page garde le dernier message au-dessus de la barre de saisie. */
[data-testid="stMainBlockContainer"], [data-testid="stMain"] .block-container, section.main .block-container {
  max-width: 780px; margin-inline: auto;
  padding: 2.2rem 1.4rem 2rem 2.4rem;
}
[data-testid="stMainBlockContainer"]::before, [data-testid="stMain"] .block-container::before,
section.main .block-container::before {
  content: ""; position: fixed; top: 0; bottom: 0; width: 1.5px; margin-left: -2.4rem;
  background: var(--marge); opacity: .85; pointer-events: none;
}
[data-testid="stMainBlockContainer"]::after, [data-testid="stMain"] .block-container::after,
section.main .block-container::after { content: ""; display: block; flex: none; height: 9rem; }

/* Marque */
.brand { display: flex; align-items: center; gap: .6rem; }
.wm { font-family: var(--titre); font-size: 1.3rem; letter-spacing: -.02em; line-height: 1; color: var(--encre); }
.wm b { font-weight: 800; }
.wm span { font-weight: 400; color: var(--stylo); margin-left: .28em; }
.brandbar { margin: 0 0 .6rem 0; }

/* Accueil */
.hero { padding: .4rem 0 .4rem 0; }
.hero-title { font-family: var(--titre); font-weight: 700; font-size: 2.7rem; line-height: 1.08;
              letter-spacing: -.03em; margin: 2.4rem 0 1rem 0; text-wrap: balance; }
.hero-sub { font-family: var(--texte); font-size: 1.1rem; line-height: 1.7; color: var(--muted);
            max-width: 34rem; margin: 0; }
.etat { margin-top: 1.1rem; font-size: .92rem; color: var(--muted); }
.etat code, .vide code { font-family: var(--mono); font-size: .85em; background: rgba(47,70,200,.08);
                         color: var(--stylo-fonce); padding: .1em .35em; border-radius: 3px; }
.vide { margin-top: 1.1rem; font-size: .95rem; color: var(--erreur); border-left: 3px solid var(--marge);
        padding: .4rem .8rem; background: rgba(216,51,74,.07); }
.rubrique { font-weight: 700; font-size: 1rem; margin: 2rem 0 .3rem 0; color: var(--encre); }

/* Questions d'exemple : lignes de cahier */
[class*="st-key-ex_"], [class*="st-key-ex_"] .stButton { width: 100%; }
[class*="st-key-ex_"] button {
  width: 100%; justify-content: flex-start; text-align: left; min-height: 3rem;
  background: transparent; border: 0; border-bottom: 1.5px solid var(--trait); border-radius: 0;
  padding: .8rem .25rem; color: var(--encre);
}
[class*="st-key-ex_"] button:hover { background: rgba(255,230,107,.55); color: var(--encre); border-bottom-color: var(--trait); }
[class*="st-key-ex_"] button > div { width: 100%; justify-content: flex-start !important; }
[class*="st-key-ex_"] button p { text-align: left !important; font-size: 1.02rem; font-weight: 600; }

/* Boutons */
.stButton > button, .stDownloadButton > button {
  font-family: var(--titre); font-weight: 600; color: var(--stylo); background: #fff;
  border: 1.5px solid var(--stylo); border-radius: 4px; transition: background .12s ease, color .12s ease;
}
.stButton > button p, .stDownloadButton > button p { color: inherit; }
.stButton > button:hover, .stDownloadButton > button:hover { background: var(--stylo); color: #fff; border-color: var(--stylo); }
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible { outline: 3px solid var(--stylo); outline-offset: 2px; }

/* Question : stylo bleu. Réponse : encre noire, police de lecture */
.q { font-family: var(--titre); font-weight: 700; font-size: 1.3rem; line-height: 1.35; letter-spacing: -.015em;
     color: var(--stylo); margin: 1.6rem 0 .2rem 0; white-space: pre-wrap; overflow-wrap: anywhere; }
[class*="st-key-msg_assistant"] { padding-bottom: 1.3rem; border-bottom: 1.5px solid var(--trait); margin-bottom: .3rem; }
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] { max-width: 42rem; }
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] p,
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] li {
  font-family: var(--texte); font-size: 1.1rem; line-height: 1.75; color: var(--encre);
}
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] h1,
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] h2,
[class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] h3 {
  font-family: var(--titre); font-size: 1.25rem; letter-spacing: -.02em; padding: .8rem 0 .2rem 0;
}
[class*="st-key-msg_assistant"] code {
  font-family: var(--mono); font-size: .88em; background: rgba(47,70,200,.08);
  color: var(--stylo-fonce); padding: .1em .35em; border-radius: 3px;
}
[class*="st-key-msg_assistant"] pre { border: 1px solid var(--trait); border-radius: 4px; }
[class*="st-key-msg_assistant"] pre code { background: none; padding: 0; color: inherit; }

/* Erreur */
[class*="st-key-msg_erreur"] { border-left: 3px solid var(--marge); background: rgba(216,51,74,.07);
                               padding: .6rem 1rem; margin: .6rem 0; }
[class*="st-key-msg_erreur"] p { font-family: var(--titre); font-size: 1rem; color: var(--erreur); margin: 0 0 .5rem 0; }
[class*="st-key-msg_erreur"] code { font-family: var(--mono); font-size: .88em; }

/* Sources : passages surlignés */
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem .5rem; margin-top: .5rem;
        font-family: var(--titre); font-size: .85rem; color: var(--muted); }
.meta .src { background: var(--surligneur); color: var(--encre); padding: .12rem .5rem; border-radius: 3px; font-weight: 500; }
.meta .src b { font-weight: 700; margin-left: .45em; font-variant-numeric: tabular-nums; }
.meta .temps { margin-left: auto; font-variant-numeric: tabular-nums; }

/* Zone de saisie */
[data-testid="stBottom"], [data-testid="stBottom"] > div { background: var(--papier) !important; }
[data-testid="stBottom"] > div { border-top: 1.5px solid var(--trait); }
[data-testid="stChatInput"] { border: 1.5px solid var(--stylo); border-radius: 6px; background: #fff; box-shadow: none; }
[data-testid="stChatInput"] > div { background: #fff !important; border-radius: 6px; }
[data-testid="stChatInput"]:focus-within { box-shadow: 0 0 0 3px rgba(47,70,200,.2); }
[data-testid="stChatInput"] textarea { font-family: var(--titre); font-size: 1.02rem; color: var(--encre); }

/* Barre latérale */
[data-testid="stSidebar"] { background: rgba(250,251,255,.97); border-right: 1.5px solid var(--trait); }
[data-testid="stSidebar"] .rubrique { margin-top: 1.6rem; font-size: .95rem; }
[data-testid="stSidebar"] .stButton, [data-testid="stSidebar"] .stDownloadButton,
[data-testid="stSidebar"] .stButton > button, [data-testid="stSidebar"] .stDownloadButton > button { width: 100%; }
[data-testid="stSidebar"] .stButton > button, [data-testid="stSidebar"] .stDownloadButton > button { justify-content: flex-start; }
.doc { font-size: .92rem; line-height: 1.35; padding: .15rem 0 .15rem .65rem; margin: .45rem 0;
       border-left: 4px solid var(--surligneur); color: var(--encre); }
.kv { display: flex; justify-content: space-between; gap: .8rem; font-size: .9rem; padding: .25rem 0; color: var(--muted); }
.kv code { font-family: var(--mono); font-size: .85em; color: var(--encre); overflow-wrap: anywhere; text-align: right; }
.aucun { font-size: .9rem; color: var(--muted); margin: .45rem 0; }

/* Conteneur technique (script de langue) : hors du flux, sans espace */
.st-key-outil_langue { position: absolute; width: 0; height: 0; overflow: hidden; }

/* Téléphone */
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"], [data-testid="stMain"] .block-container, section.main .block-container {
    padding: 1.4rem .9rem 2rem 1.7rem;
  }
  [data-testid="stMainBlockContainer"]::before, [data-testid="stMain"] .block-container::before,
  section.main .block-container::before { margin-left: -.9rem; }
  .hero-title { font-size: 2rem; margin-top: 1.6rem; }
  .hero-sub { font-size: 1.02rem; }
  .q { font-size: 1.15rem; }
  [class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] p,
  [class*="st-key-msg_assistant"] [data-testid="stMarkdownContainer"] li { font-size: 1.04rem; }
  .meta .temps { margin-left: 0; width: 100%; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------ langue de la page
# Streamlit déclare sa page en anglais : Chrome propose alors de la traduire,
# ce qui change « Bsko Study » en « Étude Bsko » et peut casser l'affichage
# (page figée, plus de défilement). On déclare la page en français et on
# interdit la traduction.
with st.container(key="outil_langue"):
    components.html(
        """<script>
        const d = window.parent.document;
        d.documentElement.lang = "fr";
        d.documentElement.setAttribute("translate", "no");
        if (!d.querySelector('meta[name="google"]')) {
          const m = d.createElement("meta");
          m.name = "google"; m.content = "notranslate";
          d.head.appendChild(m);
        }
        </script>""",
        height=0,
    )

# ------------------------------------------------------------------------ état
# st.session_state vit dans la mémoire du serveur et disparaît quand la page est
# actualisée (F5). L'historique est donc écrit dans un fichier à côté de app.py.
FICHIER_HISTORIQUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historique.json")


def charger_historique():
    try:
        with open(FICHIER_HISTORIQUE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def sauver_historique():
    try:
        with open(FICHIER_HISTORIQUE, "w", encoding="utf-8") as f:
            json.dump(st.session_state.messages, f, ensure_ascii=False, indent=1)
    except OSError:
        pass


if "messages" not in st.session_state:
    st.session_state.messages = charger_historique()


# ---------------------------------------------------------------------- outils
def nom_propre(fichier):
    base = re.sub(r"\.pdf$", "", fichier, flags=re.I)
    return re.sub(r"[_\s]+", " ", base).strip()


def documents_indexes():
    chemin = os.path.join(config.DOSSIER_DOCS, "*.pdf")
    return sorted(os.path.basename(f) for f in glob.glob(chemin))


def grouper_sources(sources):
    """['Cours.pdf p.9', 'Cours.pdf p.13'] -> [('Cours', [9, 13])]"""
    groupes, autres = {}, []
    for s in sources:
        m = re.match(r"^(?P<doc>.+?)\s+p\.(?P<page>\d+)$", s.strip())
        if m:
            groupes.setdefault(nom_propre(m["doc"]), set()).add(int(m["page"]))
        else:
            autres.append(s)
    resultat = [(doc, sorted(pages)) for doc, pages in groupes.items()]
    resultat += [(a, []) for a in autres]
    return resultat


def pages_lisibles(pages):
    """[9, 10, 11, 13] -> '9–11, 13'"""
    blocs = []
    for p in pages:
        if blocs and p == blocs[-1][1] + 1:
            blocs[-1][1] = p
        else:
            blocs.append([p, p])
    return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in blocs)


def duree_lisible(secondes):
    if secondes >= 60:
        return f"{int(secondes // 60)} min {int(secondes % 60)} s"
    return f"{secondes:.0f} s"


def bloc_meta(message):
    puces = ""
    for doc, pages in grouper_sources(message.get("sources") or []):
        pages_txt = f"<b>p. {pages_lisibles(pages)}</b>" if pages else ""
        puces += f'<span class="src">{html.escape(doc)}{pages_txt}</span>'
    label = "Sources" if puces else "Aucune page citée"
    temps = ""
    if message.get("duree"):
        temps = f'<span class="temps">répondu en {duree_lisible(message["duree"])}</span>'
    return f'<div class="meta"><span>{label}</span>{puces}{temps}</div>'


def exporter_conversation():
    lignes = [f"# Conversation {BRAND_A} {BRAND_B}", "", f"Exportée le {time.strftime('%d/%m/%Y à %H:%M')}", ""]
    for m in st.session_state.messages:
        if m.get("erreur"):
            continue
        qui = "Moi" if m["role"] == "user" else f"{BRAND_A} {BRAND_B}"
        lignes += [f"**{qui}** : {m['content']}", ""]
        if m.get("sources"):
            detail = "; ".join(
                f"{doc} (p. {pages_lisibles(pages)})" if pages else doc
                for doc, pages in grouper_sources(m["sources"])
            )
            lignes += [f"Sources : {detail}", ""]
    return "\n".join(lignes)


def afficher(message, i):
    if message["role"] == "user":
        genre = "user"
    elif message.get("erreur"):
        genre = "erreur"
    else:
        genre = "assistant"
    with st.container(key=f"msg_{genre}_{i}"):
        if genre == "user":
            # Texte brut : ce que tu tapes ne doit pas être interprété comme du Markdown.
            st.markdown(f'<div class="q">{html.escape(message["content"])}</div>', unsafe_allow_html=True)
        elif genre == "erreur":
            st.markdown(message["content"])
        else:
            st.markdown(message["content"])
            if message.get("sources"):
                st.markdown(bloc_meta(message), unsafe_allow_html=True)
            

# ---------------------------------------------------------------------- sidebar
docs = documents_indexes()

with st.sidebar:
    st.markdown(marque(30), unsafe_allow_html=True)

    st.markdown('<div class="rubrique">Cours</div>', unsafe_allow_html=True)
    if docs:
        st.markdown(
            "".join(f'<div class="doc">{html.escape(nom_propre(d))}</div>' for d in docs),
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="aucun">Aucun PDF trouvé.</div>', unsafe_allow_html=True)

    st.markdown('<div class="rubrique">Réglages</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="kv"><span>Modèle</span><code>{html.escape(str(config.MODELE_LLM))}</code></div>'
        f'<div class="kv"><span>Passages lus</span><code>{config.K}</code></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="rubrique">Conversation</div>', unsafe_allow_html=True)
    if st.button("Nouvelle conversation", icon=":material/add:"):
        st.session_state.messages = []
        sauver_historique()
        st.rerun()
    if st.session_state.messages:
        st.download_button(
            "Télécharger en Markdown",
            exporter_conversation(),
            file_name=f"bsko-study-{time.strftime('%Y-%m-%d')}.md",
            mime="text/markdown",
            icon=":material/download:",
        )

# ------------------------------------------------------------ lecture de la question
question = st.chat_input("Pose une question sur tes cours")
if not question:
    question = st.session_state.pop("en_attente", None)

# ----------------------------------------------------------------------- accueil
if not st.session_state.messages and not question:
    if docs:
        etat = f'<div class="etat">{len(docs)} PDF disponible{"s" if len(docs) > 1 else ""}</div>'
    else:
        etat = (
            f'<div class="vide">Aucun PDF dans <code>{html.escape(str(config.DOSSIER_DOCS))}</code>. '
            "Ajoute tes cours dans ce dossier pour commencer.</div>"
        )
    st.markdown(
        f'<div class="hero">{marque(44)}'
        f'<div class="hero-title" role="heading" aria-level="1">{html.escape(TITRE)}</div>'
        f'<div class="hero-sub">{html.escape(SOUS_TITRE)}</div>{etat}</div>'
        '<div class="rubrique">Pour commencer</div>',
        unsafe_allow_html=True,
    )
    for i, exemple in enumerate(EXEMPLES):
        if st.button(exemple, key=f"ex_{i}"):
            st.session_state.en_attente = exemple
            st.rerun()
else:
    st.markdown(f'<div class="brandbar">{marque(28)}</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ historique
for i, m in enumerate(st.session_state.messages):
    afficher(m, i)

# Après une erreur, ou si la page a été actualisée pendant la génération,
# la dernière question reste sans réponse : on peut la relancer sans la retaper.
dernier = st.session_state.messages[-1] if st.session_state.messages else None
if not question and dernier and (dernier.get("erreur") or dernier["role"] == "user"):
    if st.button("Relancer la question", key="reessayer", icon=":material/refresh:"):
        if dernier.get("erreur"):
            st.session_state.messages.pop()
        st.session_state.en_attente = st.session_state.messages.pop()["content"]
        sauver_historique()
        st.rerun()

# ------------------------------------------------------------ nouvelle question
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    sauver_historique()
    afficher(st.session_state.messages[-1], len(st.session_state.messages) - 1)

    with st.container(key="msg_assistant_pending"):
        debut = time.time()
        try:
            with st.spinner("Je cherche dans tes cours…"):
                reponse, sources = repondre(question)
            erreur = False
        except ConnectionError:
            reponse, sources, erreur = (
                "Ollama ne répond pas. Lance l'application Ollama (ou la commande `ollama serve`), "
                "puis clique sur Relancer la question.",
                [],
                True,
            )
        except Exception as e:
            detail = str(e).replace("`", "'")
            reponse, sources, erreur = (f"La réponse a échoué :\n\n`{detail}`", [], True)
        duree = time.time() - debut

    st.session_state.messages.append(
        {"role": "assistant", "content": reponse, "sources": sources,
         "duree": None if erreur else duree, "erreur": erreur}
    )
    sauver_historique()
    st.rerun()