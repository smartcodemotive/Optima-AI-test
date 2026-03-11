"""
Step 1: Extraction and structuring of regulatory requirements.
Parses the normative text and outputs each requirement with identifiant, short text, category, and nature (absolute/conditional).
"""

import re
from dataclasses import dataclass
from typing import Literal

from data import REGULATORY_TEXT


@dataclass
class RegulatoryRequirement:
    """Structured requirement from the regulatory text."""

    identifiant: str  # e.g. "Art.4.1", "Art. 6.2"
    texte_court: str  # short summary of the requirement
    categorie: str  # category (e.g. Securite, Documentation, Marquage)
    nature: Literal["absolue", "conditionnelle"]  # absolute or conditional


# Categories inferred from article titles
CATEGORY_MAP = {
    "4.1": "Securite generale",
    "4.2": "Dossier technique",
    "5.1": "Marquage CE",
    "5.2": "Declaration de conformite",
    "6.1": "Protection elements mobiles",
    "6.2": "Arret d'urgence",
    "7.1": "Notice d'instructions",
    "7.2": "Contenu de la notice",
    "8.1": "Evaluation des risques",
    "8.2": "Reduction des risques",
    "9.1": "Organismes notifies",
}

# Conditional requirements apply only under certain conditions (e.g. high-risk machines)
CONDITIONAL_ARTICLES = {"9.1"}  # Art. 9.1 applies only to category III/IV machines


def _normalize_article_id(match: re.Match) -> str:
    """Normalize 'Art. 4.1' -> 'Art.4.1' for consistency."""
    return f"Art.{match.group(1)}"


def extract_requirements(text: str = REGULATORY_TEXT) -> list[RegulatoryRequirement]:
    """
    Parse regulatory text and extract each requirement in a structured format.
    """
    requirements: list[RegulatoryRequirement] = []
    # Split by "Art." lines to get articles
    lines = text.strip().split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        # Match "Art. X.Y - Title" or "Art.X.Y - Title"
        art_match = re.match(r"Art\.\s*(\d+\.\d+)\s*-\s*(.+)", line.strip())
        if art_match:
            art_id = art_match.group(1)
            title = art_match.group(2).strip()
            # Collect body until next Art. or end
            body_lines: list[str] = []
            i += 1
            while i < len(lines) and not re.match(r"Art\.\s*\d+\.\d+", lines[i].strip()):
                body_lines.append(lines[i].strip())
                i += 1
            body = " ".join(body_lines).strip()
            # Build short text (title + first sentence or key phrase)
            texte_court = f"{title}: {body}" if body else title
            if len(texte_court) > 300:
                texte_court = texte_court[:297] + "..."
            categorie = CATEGORY_MAP.get(art_id, title)
            nature: Literal["absolue", "conditionnelle"] = (
                "conditionnelle" if art_id in CONDITIONAL_ARTICLES else "absolue"
            )
            identifiant = f"Art.{art_id}"
            requirements.append(
                RegulatoryRequirement(
                    identifiant=identifiant,
                    texte_court=texte_court,
                    categorie=categorie,
                    nature=nature,
                )
            )
            continue
        i += 1
    return requirements


def get_requirements() -> list[RegulatoryRequirement]:
    """Public API: return structured regulatory requirements."""
    return extract_requirements(REGULATORY_TEXT)


if __name__ == "__main__":
    for req in get_requirements():
        print(f"{req.identifiant} [{req.nature}] {req.categorie}")
        print(f"  {req.texte_court[:120]}...")
        print()
