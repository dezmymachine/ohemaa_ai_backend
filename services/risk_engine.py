def compute_rotterdam_score(
    anovulation_result: dict, hyperandrogenism_result: dict
) -> dict:
    """
    Rotterdam Criteria: 2 of 3 required for PCOS diagnosis
    1. Oligo-anovulation (irregular/absent ovulation)
    2. Hyperandrogenism (clinical or biochemical)
    3. Polycystic ovaries on ultrasound (NOT IMPLEMENTED - focusing on criteria 1&2)

    We assess criteria 1 and 2 only.
    """
    criteria_met = []
    detailed = {}

    # CRITERION 1: Anovulation
    anov_score = 0
    anov_likelihood = anovulation_result.get("anovulation_likelihood", "low")
    anov_confidence = anovulation_result.get("confidence_score", 0.0)

    if anov_likelihood == "high":
        anov_score = 45 + (anov_confidence * 5)  # 45-50
        criteria_met.append("oligo_anovulation")
    elif anov_likelihood == "moderate":
        anov_score = 25 + (anov_confidence * 15)  # 25-40
    else:
        anov_score = anov_confidence * 15  # 0-15

    anov_score = round(min(anov_score, 50), 1)

    detailed["anovulation"] = {
        "score": anov_score,
        "max_score": 50,
        "likelihood": anov_likelihood,
        "confidence": anov_confidence,
        "factors": anovulation_result.get("contributing_factors", []),
        "period_log_count": anovulation_result.get("period_log_count", 0),
        "avg_cycle_length": anovulation_result.get("avg_cycle_length"),
        "cycle_variability": anovulation_result.get("cycle_variability"),
        "is_irregular": anovulation_result.get("is_irregular", False),
    }

    # CRITERION 2: Hyperandrogenism (clinical via scan)
    hyper_score = 0
    hyper_confidence = hyperandrogenism_result.get("hyperandrogenism_confidence", 0.0)
    detected_signs = hyperandrogenism_result.get("detected_signs", [])

    # Weighted scoring of individual signs based on clinical significance
    sign_scores = {
        "hirsutism": hyperandrogenism_result.get("hirsutism_score", 0.0),
        "acne": hyperandrogenism_result.get("acne_score", 0.0),
        "alopecia": hyperandrogenism_result.get("alopecia_score", 0.0),
        "acanthosis_nigricans": hyperandrogenism_result.get(
            "acanthosis_nigricans_score", 0.0
        ),
        "oily_skin": hyperandrogenism_result.get("oily_skin_score", 0.0),
    }

    # Hirsutism and alopecia are stronger indicators for PCOS
    weighted = (
        sign_scores["hirsutism"] * 0.30
        + sign_scores["acne"] * 0.20
        + sign_scores["alopecia"] * 0.25
        + sign_scores["acanthosis_nigricans"] * 0.15
        + sign_scores["oily_skin"] * 0.10
    )

    hyper_score = round(weighted * 50 * hyper_confidence, 1)

    if hyper_score >= 25:  # More than half of max possible score
        criteria_met.append("hyperandrogenism")

    detailed["hyperandrogenism"] = {
        "score": hyper_score,
        "max_score": 50,
        "confidence": hyper_confidence,
        "individual_signs": {k: round(v, 2) for k, v in sign_scores.items()},
        "detected_signs": detected_signs,
    }

    # OVERALL ASSESSMENT
    total_score = round(anov_score + hyper_score, 1)

    if len(criteria_met) >= 2:
        risk_level = "high"
        recommendation = "Multiple Rotterdam criteria are met. Strong indicators suggest PCOS risk. Please consult a healthcare provider for clinical confirmation."
    elif len(criteria_met) == 1:
        risk_level = "moderate"
        recommendation = "One Rotterdam criterion is met. Continue tracking symptoms and consider discussing with a healthcare provider."
    else:
        risk_level = "low"
        recommendation = "No Rotterdam criteria are currently met. Continue monitoring your cycle and symptoms."

    return {
        "overall_risk_level": risk_level,
        "risk_percentage": total_score,
        "rotterdam_criteria_met": criteria_met,
        "criteria_count": len(criteria_met),
        "detailed_breakdown": detailed,
        "recommendation": recommendation,
    }
