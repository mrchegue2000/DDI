# -*- coding: utf-8 -*-
"""Patch app_simple.py : enrichit build_prediction en rapport pharmacologique complet."""
from pathlib import Path

p = Path(__file__).with_name("app_simple.py")
src = p.read_text(encoding="utf-8")

# ── 1. Remplacer HIGH_RISK_COMBOS (texte propre) ──────────────────────────
hc_start = src.index("HIGH_RISK_COMBOS = [")
hc_end = src.index("]", src.index("Cumul anticoagulant"))
hc_end = src.index("\n", hc_end) + 1
new_hc = '''HIGH_RISK_COMBOS = [
    ({"Anticoagulant"},{"NSAID"},"Risque hémorragique majoré (cumul de l'inhibition plaquettaire et de l'anticoagulation)","high"),
    ({"SSRI"},{"NSAID"},"Risque de saignement gastro-intestinal (double atteinte de l'hémostase primaire)","high"),
    ({"ACE_Inhibitor"},{"Diuretic"},"Risque d'hypotension artérielle et d'insuffisance rénale aiguë","medium"),
    ({"Beta_Blocker"},{"Calcium_Channel_Blocker"},"Risque de bradycardie sévère et de bloc atrio-ventriculaire","high"),
    ({"Benzodiazepine"},{"Antipsychotic"},"Dépression du système nerveux central potentialisée","high"),
    ({"Statin"},{"Antibiotic"},"Risque de myopathie et de rhabdomyolyse (inhibition du CYP3A4)","medium"),
    ({"SNRI"},{"NSAID"},"Risque hémorragique par atteinte plaquettaire","medium"),
    ({"Antidepressant"},{"SSRI"},"Risque de syndrome sérotoninergique","high"),
    ({"Anticonvulsant"},{"Anticonvulsant"},"Interactions pharmacocinétiques complexes (induction/inhibition enzymatique)","medium"),
    ({"Anticoagulant"},{"Anticoagulant"},"Cumul anticoagulant — risque hémorragique sévère","high"),
    ({"SSRI"},{"Mood_Stabilizer"},"Interactions sérotoninergiques (surveillance du lithium)","medium"),
]
'''
src = src[:hc_start] + new_hc + src[hc_end:]

# ── 2. Remplacer build_prediction ──────────────────────────────────────────
bp_start = src.index("def build_prediction(a: int, b: int) -> dict:")
bp_end = src.index('@auth_router.post("/api/auth/register")')
new_bp = '''def _drug_report_card(drug_id: int) -> dict:
    """Carte d'identité pharmacologique d'un médicament."""
    info = DRUG_INFO.get(drug_id, {})
    cats = get_cat(drug_id)
    return {
        "id": drug_id,
        "name": DRUG_NAMES.get(drug_id, f"Drug_{drug_id}"),
        "inn": info.get("inn", DRUG_NAMES.get(drug_id, f"Drug_{drug_id}")),
        "drug_class": info.get("drug_class", (cats[0].replace("_", " ") if cats else "Classe inconnue")),
        "categories": cats,
        "mechanism": info.get("mechanism", "Mécanisme d'action non documenté dans la base locale."),
        "indication": info.get("indication", "Non documenté"),
        "half_life": info.get("half_life", "Non documenté"),
        "color": get_color(drug_id),
    }


def build_prediction(a: int, b: int) -> dict:
    score = predict_score(a, b)
    known = (min(a, b), max(a, b)) in KNOWN_INTERACTIONS
    cats_a, cats_b = set(get_cat(a)), set(get_cat(b))
    risks = []
    for ca, cb, desc, sev in HIGH_RISK_COMBOS:
        if (cats_a & ca and cats_b & cb) or (cats_b & ca and cats_a & cb):
            risks.append({
                "rule": f"{sorted(ca)[0]} + {sorted(cb)[0]}",
                "description": desc,
                "severity": sev,
            })

    card_a = _drug_report_card(a)
    card_b = _drug_report_card(b)
    name_a, name_b = card_a["name"], card_b["name"]

    # ── Titre et statut ──
    if known and score > 0.5:
        status = "INTERACTION MÉDICAMENTEUSE IDENTIFIÉE"
        status_kind = "known"
    elif score > 0.8:
        status = "INTERACTION À RISQUE ÉLEVÉ DÉTECTÉE PAR LE MODÈLE"
        status_kind = "high"
    elif score > 0.5:
        status = "INTERACTION POSSIBLE — VIGILANCE RECOMMANDÉE"
        status_kind = "medium"
    else:
        status = "AUCUNE INTERACTION SIGNIFICATIVE DÉTECTÉE"
        status_kind = "none"

    # ── Résumé ──
    if status_kind in ("known", "high"):
        summary = (
            f"L'association {name_a} – {name_b} peut entraîner des effets indésirables"
            + (" documentés" if known else " prédits par le modèle")
            + " et nécessite une évaluation clinique avant toute co-prescription."
        )
    elif status_kind == "medium":
        summary = (
            f"L'association {name_a} – {name_b} présente un signal d'interaction modéré. "
            "Une surveillance clinique est conseillée."
        )
    else:
        summary = (
            f"Aucune interaction pharmacologique majeure n'a été identifiée entre {name_a} et {name_b} "
            "dans les données actuelles du graphe de connaissances."
        )

    # ── Explication pharmacologique (puces) ──
    pharm_points = [
        f"{name_a} ({card_a['inn']}) — {card_a['mechanism']}",
        f"{name_b} ({card_b['inn']}) — {card_b['mechanism']}",
    ]
    overlap = cats_a & cats_b
    if overlap:
        pharm_points.append(
            "Les deux molécules appartiennent à des classes thérapeutiques qui partagent des cibles "
            f"pharmacologiques communes ({', '.join(sorted(overlap))}), ce qui accroît le risque d'interaction "
            "pharmacodynamique additive."
        )
    for r in risks:
        pharm_points.append(f"Règle déclenchée ({r['rule']}) : {r['description']} — sévérité {r['severity']}.")

    # ── Conséquences possibles ──
    consequences = [r["description"] for r in risks]
    if known and not consequences:
        consequences = [
            f"Interaction documentée entre {name_a} et {name_b} dans le graphe de connaissances DDI.",
            "Surveillance clinique et adaptation posologique éventuelles en cas de co-prescription.",
        ]
    if not consequences:
        consequences = [
            "Aucune conséquence clinique majeure identifiée à partir des règles pharmacologiques actuelles.",
        ]
    if score > 0.8:
        consequences.append(
            "Score GNN élevé : le modèle recommande une vigilance renforcée même en l'absence de règle documentée."
        )

    # ── Explication GNN ──
    if score > 0.8:
        explanation = (
            f"Haute probabilité ({score:.1%}). Fort signal GNN — similarité d'embedding élevée entre "
            "les deux nœuds dans l'espace latent du graphe."
        )
    elif score > 0.5:
        explanation = (
            f"Probabilité modérée ({score:.1%}). Signal présent mais non conclusif : les voisinages "
            "des deux médicaments dans le graphe se recouvrent partiellement."
        )
    else:
        explanation = (
            f"Faible probabilité ({score:.1%}). Peu d'évidence structurelle d'interaction : "
            "les deux nœuds sont éloignés dans l'espace d'embedding appris."
        )

    # ── Conclusion ──
    if known:
        conclusion = (
            f"Une interaction pharmacologique entre {name_a} et {name_b} est documentée dans le graphe "
            "de connaissances. La prédiction du GNN doit être confrontée aux données de référence pour "
            "vérifier si le modèle retrouve cette interaction."
        )
    elif score > 0.5:
        conclusion = (
            f"Le modèle GNN prédit une interaction potentielle entre {name_a} et {name_b} "
            f"(score {score:.1%}) sans que celle-ci soit documentée dans la base. Une validation "
            "expérimentale ou clinique serait nécessaire avant toute conclusion."
        )
    else:
        conclusion = (
            f"Aucune interaction n'a été détectée entre {name_a} et {name_b}, ni par les règles "
            "pharmacologiques, ni par le modèle GNN. La co-prescription apparaît sûre au regard "
            "des données disponibles."
        )

    return {
        "drug_a": a, "drug_a_name": name_a, "drug_a_card": card_a,
        "drug_a_categories": list(get_cat(a)),
        "drug_b": b, "drug_b_name": name_b, "drug_b_card": card_b,
        "drug_b_categories": list(get_cat(b)),
        "interaction_probability": score,
        "predicted_interaction": score > 0.5,
        "known_interaction": known,
        "status": status,
        "status_kind": status_kind,
        "summary": summary,
        "pharmacological_points": pharm_points,
        "consequences": consequences,
        "explanation": explanation,
        "conclusion": conclusion,
        "risk_rules": risks,
        "gnn_table": {
            "paire": f"{name_a} – {name_b}",
            "dans_graphe": "Connue (présente dans le dataset OGBL-DDI)" if known else "Absente des données d'entraînement",
            "score": score,
            "methode": "Integrated Gradients (GraphSAGE, 256 dimensions)",
        },
        "timestamp": datetime.now().isoformat(),
    }


'''
src = src[:bp_start] + new_bp + src[bp_end:]

# ── 3. Enrichir get_drug avec inn / drug_class ────────────────────────────
old_get_drug = '''    info = DRUG_INFO.get(drug_id, {})
    return {
        "id": drug_id, "name": DRUG_NAMES[drug_id],
        "categories": get_cat(drug_id),
        "neighbor_count": len(get_neighbors(drug_id, 50)),
        "mechanism": info.get("mechanism", "Non disponible"),
        "indication": info.get("indication", "Non disponible"),
        "half_life": info.get("half_life", "Non disponible"),
    }'''
new_get_drug = '''    info = DRUG_INFO.get(drug_id, {})
    return {
        "id": drug_id, "name": DRUG_NAMES[drug_id],
        "inn": info.get("inn", DRUG_NAMES[drug_id]),
        "drug_class": info.get("drug_class", "Classe inconnue"),
        "categories": get_cat(drug_id),
        "neighbor_count": len(get_neighbors(drug_id, 50)),
        "mechanism": info.get("mechanism", "Non disponible"),
        "indication": info.get("indication", "Non disponible"),
        "half_life": info.get("half_life", "Non disponible"),
    }'''
assert old_get_drug in src, "get_drug introuvable"
src = src.replace(old_get_drug, new_get_drug)

p.write_text(src, encoding="utf-8")
print("Patch appliqué : build_prediction enrichi, HIGH_RISK_COMBOS nettoyé, get_drug enrichi.")
