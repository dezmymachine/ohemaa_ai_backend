from datetime import datetime, date
from typing import List, Dict, Any, Optional


def assess_anovulation(
    profile: Optional[Dict], period_logs: List[Dict], symptoms: Optional[Dict]
) -> Dict:
    """
    Assess anovulation status based on:
    - Cycle regularity from period logs
    - Self-reported period regularity
    - Symptom patterns
    """
    contributing = []
    confidence = 0.0

    # Analyze period logs for cycle patterns
    if period_logs and len(period_logs) >= 2:
        # Sort dates and calculate cycle lengths
        try:
            dates = []
            for p in period_logs:
                if "period_start_date" in p:
                    dates.append(date.fromisoformat(p["period_start_date"]))

            dates.sort()
            if len(dates) >= 2:
                cycles = []
                for i in range(len(dates) - 1):
                    cycle_length = (dates[i + 1] - dates[i]).days
                    if 15 <= cycle_length <= 50:  # Reasonable bounds
                        cycles.append(cycle_length)

                if cycles:
                    avg_cycle = sum(cycles) / len(cycles)
                    variability = max(cycles) - min(cycles) if len(cycles) > 1 else 0

                    is_irregular = False
                    irregular_reasons = []

                    # Oligomenorrhea: cycles > 35 days
                    if avg_cycle > 35:
                        is_irregular = True
                        irregular_reasons.append("oligomenorrhea (cycles > 35 days)")
                        confidence += 0.4

                    # Polymenorrhea: cycles < 21 days
                    if avg_cycle < 21:
                        is_irregular = True
                        irregular_reasons.append("polymenorrhea (cycles < 21 days)")
                        confidence += 0.3

                    # High variability: > 9 days difference
                    if variability > 9:
                        is_irregular = True
                        irregular_reasons.append(
                            f"high cycle variability ({variability} days)"
                        )
                        confidence += 0.2

                    # Amenorrhea proxy: very few logs over long period
                    if len(period_logs) < 3:
                        contributing.append("insufficient_period_data")
                        confidence -= 0.1

                    if is_irregular:
                        contributing.extend(irregular_reasons)
                else:
                    contributing.append("invalid_period_data")
            else:
                contributing.append("insufficient_dates_for_calculation")
        except Exception as e:
            contributing.append(f"period_data_error: {str(e)}")
    else:
        # No period data - rely on self-report from profile
        if profile:
            periods_regular = profile.get("periods_regular")
            if periods_regular == False:
                contributing.append("self_reported_irregular_periods")
                confidence += 0.3
            elif periods_regular == "not_sure":
                contributing.append("uncertain_period_regularity")
                confidence += 0.1
            elif periods_regular == True:
                contributing.append("self_reported_regular_periods")
                confidence -= 0.2
            else:
                contributing.append("no_period_regularity_data")
        else:
            contributing.append("no_profile_data")

    # Birth control can mask anovulation
    if (
        profile
        and profile.get("birth_control_method")
        and profile["birth_control_method"] not in ["none", "", None]
    ):
        contributing.append("on_birth_control_may_mask_patterns")
        confidence -= 0.15

    # Symptom correlation - hormonal symptoms suggest possible anovulation
    if symptoms:
        hormonal_symptoms = 0
        if symptoms.get("has_mood_swings"):
            hormonal_symptoms += 1
        if symptoms.get("has_fatigue"):
            hormonal_symptoms += 1
        if symptoms.get("has_weight_gain"):
            hormonal_symptoms += 1

        if hormonal_symptoms >= 2:
            contributing.append("multiple_hormonal_symptoms_present")
            confidence += 0.15
        elif hormonal_symptoms == 1:
            contributing.append("single_hormonal_symptom_present")
            confidence += 0.05

    likelihood = "low"
    if confidence >= 0.5:
        likelihood = "high"
    elif confidence >= 0.25:
        likelihood = "moderate"

    confidence = max(0.0, min(1.0, confidence))

    # Calculate additional metrics for return
    period_log_count = len(period_logs) if period_logs else 0
    avg_cycle_length = None
    cycle_variability = None
    is_irregular_flag = likelihood in ["moderate", "high"]

    if period_logs and len(period_logs) >= 2:
        try:
            dates = []
            for p in period_logs:
                if "period_start_date" in p:
                    dates.append(date.fromisoformat(p["period_start_date"]))

            dates.sort()
            if len(dates) >= 2:
                cycles = []
                for i in range(len(dates) - 1):
                    cycle_length = (dates[i + 1] - dates[i]).days
                    if 15 <= cycle_length <= 50:
                        cycles.append(cycle_length)

                if cycles:
                    avg_cycle_length = round(sum(cycles) / len(cycles), 1)
                    if len(cycles) > 1:
                        cycle_variability = max(cycles) - min(cycles)
        except:
            pass

    return {
        "anovulation_likelihood": likelihood,
        "confidence_score": round(confidence, 2),
        "contributing_factors": contributing,
        "period_log_count": period_log_count,
        "avg_cycle_length": avg_cycle_length,
        "cycle_variability": cycle_variability,
        "is_irregular": is_irregular_flag,
    }
