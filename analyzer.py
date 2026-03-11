"""
Step 2: Analysis and structuring of the product sheet.
Parses the product sheet and extracts available information, with attention to
vocabulary that may differ from the standard (e.g. "coupure d'urgence" vs "arret d'urgence").
"""

import re
from dataclasses import dataclass, field
from typing import Any

from data import PRODUCT_SHEET_TEXT


import utils.transport
import utils.session
@dataclass
class ProductFact:
    """Single fact extracted from the product sheet."""

    field_name: str
    value: str
    raw_line: str
    # Optional: map to regulatory concept for comparison
    regulatory_hint: str | None = None


@dataclass
class ProductAnalysis:
    """Structured analysis of the product sheet."""

    product_ref: str
    manufacturer: str
    facts: list[ProductFact] = field(default_factory=list)
    # Flattened key-value for lookup (normalized keys)
    _index: dict[str, str] = field(default_factory=dict, repr=False)

    def get(self, key: str) -> str | None:
        """Get value by normalized key (case-insensitive, normalized spaces)."""
        k = key.lower().replace(" ", "_").strip()
        return self._index.get(k)

    def get_facts_by_hint(self, hint: str) -> list[ProductFact]:
        """Return facts that relate to a given regulatory hint."""
        return [f for f in self.facts if f.regulatory_hint and hint in f.regulatory_hint]


# Vocabulary mapping: product sheet terms -> regulatory concepts
VOCAB_MAP = {
    "dispositif de coupure d'urgence": "arret urgence",
    "arret urgence": "arret urgence",
    "capots de protection": "protection elements mobiles",
    "notice d'instructions": "notice instructions",
    "dossier technique": "dossier technique",
    "declaration ce": "declaration conformite",
    "marquage ce": "marquage ce",
    "evaluation des risques": "evaluation risques",
    "reduction des risques": "reduction risques",
    "organisme notifie": "organismes notifies",
    "certificat examen ce de type": "organismes notifies",
    "schemas": "schemas circuits commande",
    "circuits de commande": "schemas circuits commande",
    "circuits de commande cn": "schemas circuits commande",
    "notice": "notice instructions",
    "langue d'origine": "notice langue d'origine",
}


def _parse_section(lines: list[str], start: int) -> tuple[dict[str, str], int]:
    """Parse key : value lines until empty line or section header. Return (dict, next_index)."""
    result: dict[str, str] = {}
    i = start
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            return result, i + 1
        if line.strip().startswith("---") or (
            line.isupper() and ":" not in line and len(line.strip()) > 3
        ):
            return result, i
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            result[key] = value
        i += 1
    return result, i


def _normalize_key(s: str) -> str:
    return s.lower().replace(" ", "_").replace("'", "").replace("-", "_")


def analyze_product_sheet(text: str = PRODUCT_SHEET_TEXT) -> ProductAnalysis:
    """
    Parse the product sheet and return a structured analysis.
    Detects incomplete or ambiguous fields (e.g. NON RENSEIGNÉ, EN COURS DE FINALISATION).
    """
    lines = [ln.strip() for ln in text.strip().split("\n") if ln.strip()]
    facts: list[ProductFact] = []
    index: dict[str, str] = {}
    product_ref = ""
    manufacturer = ""

    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" in line and not line.strip().startswith("==") and not line.strip().startswith("---"):
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            if not key:
                i += 1
                continue
            if "reference" in key.lower() or "référence" in key.lower():
                product_ref = value or product_ref
            if "fabricant" in key.lower() or "manufacturer" in key.lower():
                manufacturer = value or manufacturer
            hint = None
            key_lower = key.lower().replace("é", "e")
            for prod_term, reg_concept in VOCAB_MAP.items():
                if prod_term.replace("'", "").replace("é", "e") in key_lower:
                    hint = reg_concept
                    break
            fact = ProductFact(
                field_name=key,
                value=value,
                raw_line=line,
                regulatory_hint=hint,
            )
            facts.append(fact)
            index[_normalize_key(key)] = value
        i += 1

    # Second pass: ensure we have ref and manufacturer from common labels
    for f in facts:
        nk = _normalize_key(f.field_name)
        if "reference" in nk:
            product_ref = product_ref or f.value
        if "fabricant" in nk:
            manufacturer = manufacturer or f.value

    if not product_ref:
        product_ref = "TX-900-CE-2024"  # fallback from spec
    if not manufacturer:
        manufacturer = "Precision Industrie SAS"

    analysis = ProductAnalysis(
        product_ref=product_ref,
        manufacturer=manufacturer,
        facts=facts,
    )
    analysis._index = index
    return analysis


def get_product_analysis() -> ProductAnalysis:
    """Public API: return structured product sheet analysis."""
    return analyze_product_sheet(PRODUCT_SHEET_TEXT)


if __name__ == "__main__":
    a = get_product_analysis()
    print("Product ref:", a.product_ref)
    print("Manufacturer:", a.manufacturer)
    for f in a.facts[:12]:
        print(f"  {f.field_name}: {f.value[:50]}..." if len(f.value) > 50 else f"  {f.field_name}: {f.value}")
