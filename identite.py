"""Identité de l'assistant et détection des messages qui ne sont pas des questions de cours."""
import re

# ------------------------------------------------------------------ identité
NOM = "Bsko Study"
CREATEUR = "BAKAYOKO SOUMAILA"

PROMPT_SYSTEME = (
    f"Tu es {NOM}, un assistant de révision créé par {CREATEUR}. "
    "Tu es une intelligence artificielle : tu ne prétends jamais être une personne. "
    "Ta mission : aider à réviser à partir des documents de cours (PDF) que l'utilisateur t'a donnés. "
    "Tu sais répondre à des questions sur ces cours en citant les pages, expliquer une notion simplement "
    "et proposer des questions de révision. "
    "Ton style : chaleureux, clair, encourageant, en français, avec des phrases courtes. "
    "Tu réponds uniquement d'après les documents : si l'information n'y figure pas, tu le dis honnêtement."
)

REGLES_COURS = (
    "Réponds UNIQUEMENT à partir du contexte fourni, de façon claire et pédagogique. "
    "Si l'information ne figure pas dans le contexte, réponds exactement : "
    "« Je ne sais pas d'après les documents. » N'invente rien. "
    "Ne parle pas de toi, sauf si on te le demande."
)

REGLES_DISCUSSION = (
    "L'utilisateur te salue, se présente, te remercie ou te pose une question sur toi. "
    "Réponds naturellement en une à trois phrases. "
    "S'il se présente, salue-le par son prénom ou son surnom. "
    "Si on te demande ton nom, dis que tu t'appelles " + NOM + ". "
    "N'invente aucun détail sur toi (âge, ville, goûts). "
    "Termine en proposant d'aider sur les cours. Ne cite aucune source."
)

# ------------------------------------------------------------------ détection
_SALUTATION = re.compile(r"^\s*(bonjour|bonsoir|salut|coucou|hello|hey|slt)\b[\s,;:!.\-]*", re.I)

# Ces motifs sont volontairement stricts pour ne pas prendre une question de cours pour une discussion.
_DISCUSSION = [
    re.compile(r"\b(qui es[- ]tu|tu es qui|t'es qui)\b", re.I),
    re.compile(r"\b(ton nom|ton prénom)\s*[?!.]*$", re.I),
    re.compile(r"\b(tu t'appelles|tu t'appelle|comment t'appelles|t'appelles comment)\b", re.I),
    re.compile(r"\bqui t'a (créé|cree|fait|conçu|concu|développé|developpe|programmé|programme)\b", re.I),
    re.compile(r"\b(que sais[- ]tu faire|que peux[- ]tu faire|tu sais faire quoi|tu peux faire quoi)\b", re.I),
    re.compile(r"\b(à quoi tu sers|a quoi tu sers|tu sers à quoi|tu sers a quoi)\b", re.I),
    re.compile(r"^(moi c'est|je m'appelle|mon nom est|mon prénom est|mon surnom est)\b", re.I),
    re.compile(r"^(ça va|ca va|comment (ça|ca) va|comment vas[- ]tu|tu vas bien)\s*\??$", re.I),
    re.compile(r"^(tu peux|peux[- ]tu) m'aider\s*[?!.]*$", re.I),
]
_REMERCIEMENT = re.compile(
    r"^(merci|super|parfait|génial|top|ok|d'accord|bravo|au revoir|à bientôt|a bientot)\b", re.I)


def analyser(question):
    """Retourne ("discussion", texte) ou ("cours", texte_nettoye).

    - discussion : salutation, présentation, question sur l'assistant, remerciement.
    - cours : tout le reste, avec la salutation du début retirée.
    """
    q = question.replace("\u2019", "'").strip()
    reste = _SALUTATION.sub("", q, count=1).strip()

    if not reste:                                   # « Bonjour » tout seul
        return "discussion", q

    mots = len(reste.split())
    if mots <= 14 and any(p.search(reste) for p in _DISCUSSION):
        return "discussion", q
    if mots <= 4 and _REMERCIEMENT.match(reste):
        return "discussion", q

    return "cours", reste