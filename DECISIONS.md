# Technical decisions and ambiguous cases

## 1. No LLM / no external API

The specification allows either an LLM or a semantic PyTorch approach. This implementation uses **rule-based comparison** only:

- **Reason**: The statement says "No files to download, no external API required." To avoid any dependency on keys or network, the solution uses no LLM and no embedding API.
- **What an LLM would bring**:
  - **Pros**: Better handling of paraphrasing and synonyms (e.g. "dispositif de coupure d'urgence" vs "arret d'urgence"); ability to infer compliance from long, implicit descriptions; fewer hand-written rules.
  - **Limits**: Need for an API key or local model; less deterministic results; possible over/under-interpretation unless prompts and checks are very strict.
- **What we did instead**: Explicit mapping of product-sheet vocabulary to regulatory concepts (e.g. "Dispositif de coupure d'urgence" → Art. 6.2 emergency stop), and one rule per article with clear criteria for BLOQUANT / MAJEUR / AMBIGU.

---

## 2. Ambiguous cases identified

### Art. 8.1 — Risk assessment lifecycle

- **Requirement**: Risk assessment must cover the **entire lifecycle** of the machine and be documented.
- **Product**: "Evaluation des risques : REALISEE - phase d'utilisation (ref EVR-TX900-2024)".
- **Ambiguity**: It is not stated whether other phases (design, transport, end-of-life, etc.) are covered. The sheet mentions only the "phase d'utilisation". We classify this as **AMBIGU** and document it in the report so that a human can request clarification or additional evidence.

### Art. 4.2 — Control circuit diagrams

- **Requirement**: Technical file must include diagrams of control circuits (electrical, hydraulic, pneumatic).
- **Product**: Electrical and lubrication diagrams are present; "Schemas des circuits de commande CN" are "EN COURS DE FINALISATION".
- **Decision**: Treated as **MAJEUR** (incomplete technical file), not BLOQUANT, because part of the required diagrams exists and the rest is in progress. A stricter reading could consider it BLOQUANT until all are finalised.

### Art. 7.1 — Languages and original manual

- **Requirement**: Manual in the official language of each Member State where the machine is placed on the market; **and** the manufacturer’s **original-language** version must be supplied.
- **Product**: Manual in French and German; target markets include France, Germany, **Spain**; "Version notice langue d'origine (anglais) : NON INCLUSE dans la livraison standard."
- **Traps detected**:
  1. **Spanish**: Spain is a target market; the manual is only stated as present in French and German → **BLOQUANT** (missing language).
  2. **Original language**: The original language (English) is explicitly not included in standard delivery → **BLOQUANT** (requirement not met).

---

## 3. Vocabulary differences (product vs standard)

Deliberate differences in the product sheet were handled by explicit mapping:

| Product sheet term | Regulatory concept |
|--------------------|--------------------|
| Dispositif de coupure d'urgence | Art. 6.2 — Arret d'urgence |
| Capots de protection sur broche et zone d'usinage | Art. 6.1 — Protection des elements mobiles |
| Certification arret urgence : conforme EN ISO 13850 | EN 13850 (equivalent standard) |
| Dossier technique : COMPLET | Art. 4.2 — Dossier technique |

So "different vocabulary" is handled by rules and a small synonym map rather than by an LLM.

---

## 4. Art. 9.1 — Notified body (conditional)

- **Requirement**: For **high-risk (category III or IV)** machines, a notified body is mandatory and issues a CE type-examination certificate.
- **Product**: "Categorie machine : risque standard (non classee categorie III ou IV)". "Numero organisme notifie : NON RENSEIGNE", "Certificat examen CE de type : NON FOURNI."
- **Decision**: The machine is explicitly **not** category III or IV, so Art. 9.1 is **conditional and not applicable**. We do **not** report a gap for missing notified body number or certificate. The blue box in the statement about high-risk machines is context; we only apply it when the product is actually category III or IV. Logic checks for "categorie iii" / "categorie iv" and excludes the case where the text says "non classee categorie III ou IV" / "risque standard".

---

## 5. Empty / missing fields

- **Robustness**: `_get_fact()` returns `None` when no matching field exists. `_has_positive(None)` is False, `_has_negative(None)` is True, so missing fields are treated as non-compliant or negative as appropriate.
- **List of standards**: The "list of applied standards" field contains the norm references (e.g. "EN ISO 23125:2015, EN ISO 13849-1") rather than the word "PRESENT". The comparator treats the presence of "EN ISO" (or similar) in that field as satisfying the requirement.

---

## 6. Module layout

- **Separate modules** were chosen (`extractor`, `analyzer`, `comparator`, `report`, `data`) to separate responsibilities and make the pipeline easy to test and extend. A single-file version would be possible but harder to maintain and to justify in terms of "separation of responsibilities" required by the evaluation criteria.

---

## 7. What blocked or could be improved

- **Nothing blocking**: The pipeline runs in one command and produces the report.
- **Possible improvements**:
  - Add unit tests per module (extractor, analyzer, comparator).
  - Support loading regulatory text and product sheet from files (e.g. JSON/Markdown) for reuse on other products.
  - If an LLM were allowed: use it only for borderline cases (e.g. Art. 8.1 lifecycle) and keep rule-based logic for clear BLOQUANT/MAJEUR so the audit remains auditable.
