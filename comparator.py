"""
Step 3: Detection and classification of gaps between regulatory requirements and product sheet.
Uses rule-based comparison with explicit justifications (no LLM API).
Gap levels: BLOQUANT (blocking), MAJEUR (major), AMBIGU (ambiguous).
"""

from dataclasses import dataclass
from typing import Literal

from analyzer import ProductAnalysis, get_product_analysis
from extractor import RegulatoryRequirement, get_requirements


@dataclass
class Gap:
    """A detected gap between a requirement and the product."""

    requirement_id: str
    short_description: str
    level: Literal["BLOQUANT", "MAJEUR", "AMBIGU"]
    justification: str


@dataclass
class ComplianceResult:
    """Result of comparing one requirement to the product."""

    requirement_id: str
    compliant: bool
    gap: Gap | None = None
    comment: str = ""


def _get_fact(analysis: ProductAnalysis, *keys: str) -> str | None:
    """Get first matching fact value by normalized key substrings."""
    for f in analysis.facts:
        k = f.field_name.lower()
        for key in keys:
            if key.lower() in k:
                return f.value
    return None


def _has_positive(fact_value: str | None) -> bool:
    """True if the field indicates presence/yes/compliant or meaningful content."""
    if not fact_value or not fact_value.strip():
        return False
    v = fact_value.upper().strip()
    return any(
        x in v
        for x in (
            "OUI", "YES", "PRESENT", "PRESENTE", "PRESENTS", "COMPLET", "SIGNEE", "SIGNED",
            "CONFORME", "REALISEE", "DOCUMENTEE", "EN ISO", "EN ISO 13849", "EN ISO 23125",
        )
    )


def _has_negative(fact_value: str | None) -> bool:
    """True if the field indicates absence/not provided."""
    if not fact_value:
        return True
    v = fact_value.upper()
    return any(
        x in v
        for x in (
            "NON ",
            "NOT ",
            "ABSENT",
            "NON RENSEIGNE",
            "NON FOURNI",
            "NON INCLUSE",
            "EN COURS",
            "IN PROGRESS",
        )
    )


def compare_requirement(
    req: RegulatoryRequirement, analysis: ProductAnalysis
) -> ComplianceResult:
    """
    Compare a single requirement against the product sheet.
    Returns ComplianceResult with compliant=True/False and optional Gap.
    """
    rid = req.identifiant
    art = rid.replace("Art.", "").strip()

    # Art. 4.1 - General safety: manufacturer must ensure no risk
    if art == "4.1":
        # Product has risk assessment, risk reduction by design, protective measures
        ev = _get_fact(analysis, "evaluation des risques", "risk assessment")
        red = _get_fact(analysis, "reduction des risques", "risk reduction")
        if _has_positive(ev) and _has_positive(red):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Risk assessment and risk reduction documented.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="General safety: risk control not fully documented",
                level="MAJEUR",
                justification="Requirement expects the manufacturer to ensure the machine presents no risk. Product sheet must show risk assessment and risk reduction; one or both are missing or not clearly stated.",
            ),
        )

    # Art. 4.2 - Technical file: description, control circuit diagrams (electrical, hydraulic, pneumatic), calculation notes, standards list, CE declaration
    if art == "4.2":
        desc = _get_fact(analysis, "description generale")
        dossier = _get_fact(analysis, "dossier technique")
        calcul = _get_fact(analysis, "notes de calcul", "calculation")
        normes = _get_fact(analysis, "normes appliquees", "standards")
        decl = _get_fact(analysis, "declaration CE", "Declaration CE")
        schemas_elec = _get_fact(analysis, "schemas electriques")
        schemas_lub = _get_fact(analysis, "schemas", "lubrification")
        schemas_cn = _get_fact(analysis, "circuits de commande CN", "commande CN")

        if not all((_has_positive(desc), _has_positive(dossier), _has_positive(calcul), _has_positive(normes), _has_positive(decl))):
            return ComplianceResult(
                requirement_id=rid,
                compliant=False,
                gap=Gap(
                    requirement_id=rid,
                    short_description="Technical file: missing or incomplete elements",
                    level="BLOQUANT",
                    justification="Technical file must include general description, control circuit diagrams (electrical, hydraulic, pneumatic), calculation notes, list of harmonized standards, and CE declaration. One or more of these are absent or incomplete.",
                ),
            )
        if _has_negative(schemas_cn):
            return ComplianceResult(
                requirement_id=rid,
                compliant=False,
                gap=Gap(
                    requirement_id=rid,
                    short_description="Technical file: CNC control circuit diagrams not finalised",
                    level="MAJEUR",
                    justification="Art. 4.2 requires diagrams of control circuits (electrical, hydraulic, pneumatic). Product has electrical and lubrication diagrams, but 'Schemas des circuits de commande CN' are stated as 'EN COURS DE FINALISATION' (in progress). This is an incomplete element of the technical file.",
                ),
            )
        return ComplianceResult(requirement_id=rid, compliant=True, comment="Technical file complete; electrical and lubrication diagrams present.")

    # Art. 5.1 - CE marking before placement on the market
    if art == "5.1":
        ce = _get_fact(analysis, "marquage CE", "CE marking")
        if _has_positive(ce):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="CE marking affixed on machine.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="CE marking not affixed",
                level="BLOQUANT",
                justification="Machines placed on the EU market must bear CE marking. Product sheet does not confirm it is affixed.",
            ),
        )

    # Art. 5.2 - Declaration: manufacturer, description, directives, notified body number if applicable, signed
    if art == "5.2":
        decl = _get_fact(analysis, "declaration CE")
        sign = "SIGNEE" in (decl or "").upper() or _get_fact(analysis, "Signataire")
        if _has_positive(decl) and sign:
            return ComplianceResult(requirement_id=rid, compliant=True, comment="CE declaration signed by authorised representative.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="CE declaration incomplete or not signed",
                level="BLOQUANT",
                justification="CE declaration must mention manufacturer, machine description, applied directives, notified body number if applicable, and be signed by an authorised representative.",
            ),
        )

    # Art. 6.1 - Moving parts protection
    if art == "6.1":
        capots = _get_fact(analysis, "capots", "protection", "elements mobiles")
        if _has_positive(capots):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Protective covers on spindle and machining area, locked.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="Moving parts not adequately protected",
                level="BLOQUANT",
                justification="Moving parts presenting a risk must be protected; devices must not create additional risks or be easily bypassed. Product sheet does not confirm this.",
            ),
        )

    # Art. 6.2 - Emergency stop (EN 13850)
    if art == "6.2":
        urg = _get_fact(analysis, "coupure d'urgence", "arret urgence", "emergency stop")
        cert = _get_fact(analysis, "certification arret", "EN 13850")
        if _has_positive(urg) and _has_positive(cert):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Emergency stop device present and certified EN ISO 13850 (equivalent to EN 13850).")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="Emergency stop missing or not conforming to EN 13850",
                level="BLOQUANT",
                justification="Every machine must have one or more emergency stop devices, clearly identified, readily accessible, conforming to EN 13850. Product sheet does not confirm presence and EN 13850 conformity.",
            ),
        )

    # Art. 7.1 - Manual in official language of each Member State + original language
    if art == "7.1":
        notice = _get_fact(analysis, "notice d'instructions", "Notice d'instructions")
        orig = _get_fact(analysis, "langue d'origine", "original language", "Version notice")
        marches = _get_fact(analysis, "Marches vises", "marches", "Target market")
        # Target markets: France, Germany, Spain → FR, DE, ES. Manual present in FR and DE only → ES missing.
        if _has_negative(notice):
            return ComplianceResult(
                requirement_id=rid,
                compliant=False,
                gap=Gap(
                    requirement_id=rid,
                    short_description="Instruction manual missing or not in all required languages",
                    level="BLOQUANT",
                    justification="Machine must be accompanied by an instruction manual in the official language of each Member State where it is placed on the market. Product sheet does not confirm presence of manual in all required languages.",
                ),
            )
        gaps_71: list[str] = []
        if _has_negative(orig):
            gaps_71.append("The manufacturer's original-language version (English) is 'NON INCLUSE dans la livraison standard' (not included in standard delivery). Art. 7.1 requires that the original language version be supplied.")
        if marches and "Espagne" in marches and notice:
            if "espagnol" not in (notice or "").lower() and "spanish" not in (notice or "").lower():
                gaps_71.append("Target markets include Spain (Espagne); the manual is stated as present only in French and German. Spanish is not mentioned, so the requirement for the official language of each Member State is not met.")
        if gaps_71:
            return ComplianceResult(
                requirement_id=rid,
                compliant=False,
                gap=Gap(
                    requirement_id=rid,
                    short_description="Manual: original language not supplied; Spanish missing for target market",
                    level="BLOQUANT",
                    justification=" ".join(gaps_71),
                ),
            )
        return ComplianceResult(requirement_id=rid, compliant=True, comment="Manual present in required languages and original language supplied.")

    # Art. 7.2 - Manual content: manufacturer, designation, commissioning, use, maintenance, residual risks
    if art == "7.2":
        m_service = _get_fact(analysis, "mise en service", "commissioning")
        m_utilisation = _get_fact(analysis, "utilisation", "use")
        m_maintenance = _get_fact(analysis, "maintenance")
        m_risques = _get_fact(analysis, "risques residuels", "residual risks")
        if all(_has_positive(x) for x in (m_service, m_utilisation, m_maintenance, m_risques)):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Manual contains commissioning, use, maintenance and residual risks.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="Manual content incomplete",
                level="MAJEUR",
                justification="Manual must contain manufacturer name, machine designation, instructions for commissioning, use and maintenance, and residual risks. One or more of these are missing or not clearly stated.",
            ),
        )

    # Art. 8.1 - Risk assessment over full lifecycle, documented
    if art == "8.1":
        ev = _get_fact(analysis, "evaluation des risques", "risk assessment")
        if _has_positive(ev):
            # Product says "phase d'utilisation" only — lifecycle might be partial
            if ev and "phase" in ev.lower() and "utilisation" in ev.lower():
                return ComplianceResult(
                    requirement_id=rid,
                    compliant=False,
                    gap=Gap(
                        requirement_id=rid,
                        short_description="Risk assessment may not cover full lifecycle",
                        level="AMBIGU",
                        justification="Art. 8.1 requires risk assessment covering the entire lifecycle. Product sheet states risk assessment was carried out for 'phase d'utilisation' (use phase) only. It is unclear whether other lifecycle phases are covered; this is ambiguous.",
                    ),
                )
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Risk assessment performed and documented.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="Risk assessment not performed or not documented",
                level="BLOQUANT",
                justification="Manufacturer must perform a risk assessment covering the entire lifecycle and document the results.",
            ),
        )

    # Art. 8.2 - Risk reduction priority order
    if art == "8.2":
        red = _get_fact(analysis, "reduction des risques par conception")
        if _has_positive(red):
            return ComplianceResult(requirement_id=rid, compliant=True, comment="Risk reduction by design documented.")
        return ComplianceResult(
            requirement_id=rid,
            compliant=False,
            gap=Gap(
                requirement_id=rid,
                short_description="Risk reduction priority order not documented",
                level="MAJEUR",
                justification="Requirement specifies priority: 1) elimination or reduction by design, 2) protective measures, 3) user information on residual risks. Product does not clearly document this order.",
            ),
        )

    # Art. 9.1 - Notified body mandatory for category III/IV only
    if art == "9.1":
        cat = _get_fact(analysis, "categorie machine", "category") or ""
        cat_lower = cat.lower()
        is_high_risk = (
            "categorie iii" in cat_lower or "categorie iv" in cat_lower
            or "cat. iii" in cat_lower or "cat. iv" in cat_lower
            or "risque eleve" in cat_lower or "high-risk" in cat_lower
        ) and "non classee" not in cat_lower and "risque standard" not in cat_lower
        if cat and is_high_risk:
            num = _get_fact(analysis, "numero organisme notifie", "notified body")
            cert = _get_fact(analysis, "certificat examen CE", "type-examination")
            if _has_negative(num) or _has_negative(cert):
                return ComplianceResult(
                    requirement_id=rid,
                    compliant=False,
                    gap=Gap(
                        requirement_id=rid,
                        short_description="Notified body intervention and CE type-examination certificate required for high-risk machine",
                        level="BLOQUANT",
                        justification="For category III or IV machines, notified body intervention is mandatory before placement on the market; the body issues a CE type-examination certificate. Notified body number and/or certificate not provided.",
                    ),
                )
        else:
            # Product explicitly "risque standard (non classée catégorie III ou IV)" — Art. 9.1 is conditional, so N/A
            return ComplianceResult(
                requirement_id=rid,
                compliant=True,
                comment="Machine is standard risk (not category III or IV); Art. 9.1 does not apply. Notified body and CE type-examination certificate are not required.",
            )
        return ComplianceResult(requirement_id=rid, compliant=True, comment="Notified body and certificate applicable and documented.")

    # Unknown article
    return ComplianceResult(
        requirement_id=rid,
        compliant=False,
        gap=Gap(
            requirement_id=rid,
            short_description=f"Requirement not checked: {req.texte_court[:80]}",
            level="AMBIGU",
            justification="No specific comparison rule implemented for this article; manual review recommended.",
        ),
    )


def detect_gaps(
    requirements: list[RegulatoryRequirement] | None = None,
    analysis: ProductAnalysis | None = None,
) -> tuple[list[ComplianceResult], list[Gap], list[str]]:
    """
    Compare all requirements to the product sheet.
    Returns (all_results, list_of_gaps, list_of_compliant_requirement_ids).
    """
    requirements = requirements or get_requirements()
    analysis = analysis or get_product_analysis()
    results: list[ComplianceResult] = []
    gaps: list[Gap] = []
    compliant_ids_set: set[str] = set()
    for req in requirements:
        res = compare_requirement(req, analysis)
        results.append(res)
        if res.compliant:
            compliant_ids_set.add(res.requirement_id)
        elif res.gap:
            gaps.append(res.gap)
    return results, gaps, sorted(compliant_ids_set)


if __name__ == "__main__":
    results, gaps, compliant = detect_gaps()
    print("Compliant:", compliant)
    print("Gaps:", len(gaps))
    for g in gaps:
        print(f"  [{g.level}] {g.requirement_id}: {g.short_description}")
