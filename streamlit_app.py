"""Public synthetic-only KYC demo. No API calls or server-side output writes."""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from load_case import load_kyc_case
from validate_case import validate_kyc_case
from risk_metrics import calculate_risk_metrics
from review_generator import generate_kyc_review
from output_formatter import build_final_output
from evidence_validator import validate_ai_evidence


def run_demo(case):
    case = validate_kyc_case(case)
    metrics = calculate_risk_metrics(case)
    review = generate_kyc_review(case)
    review["human_review_required"] = True
    output = build_final_output(
        review=review, generation_mode="deterministic_demo",
        model_used="none", source_data=case, prompt_version="not_applicable",
    )
    output["evidence_validation"] = validate_ai_evidence(case, output)
    return metrics, output


def main():
    st.set_page_config(page_title="KYC Review Assistant", layout="wide")
    st.title("KYC Review Assistant")
    st.caption("Financial Crime Compliance | Synthetic portfolio demonstration")
    st.info("Offline deterministic mode — no LLM is called. This is not a production KYC system. Human assessment is required.")
    case = load_kyc_case(str(ROOT / "data" / "kyc_case_001.json"))
    st.subheader("Synthetic customer case")
    st.write(f"{case['customer_id']} | {case['customer_type']} | {case['country']}")
    st.write("Existing risk rating:", case["risk_rating"])
    with st.expander("View source case"):
        st.json(case)
    if st.button("Run KYC review", type="primary"):
        st.session_state["demo_result"] = run_demo(case)
    if "demo_result" not in st.session_state:
        return
    metrics, output = st.session_state["demo_result"]
    a, b, c = st.columns(3)
    a.metric("Expected monthly volume", f"CHF {metrics['expected_monthly_volume_chf']:,.0f}")
    b.metric("Observed monthly volume", f"CHF {metrics['actual_monthly_volume_chf']:,.0f}")
    c.metric("Volume variance", f"{metrics['volume_variance_pct']:+.1f}%")
    st.write("Unexpected destination countries:", ", ".join(metrics["unexpected_countries"]) or "None")
    st.caption("Volume differences, ownership concentration and geography are contextual observations, not proof of wrongdoing.")
    st.subheader("Deterministic draft review")
    review = output["kyc_review"]
    st.write(review["risk_summary"])
    for item in review["key_risk_indicators"]:
        st.write("• " + item)
    st.write("Suggested next step:", review["recommended_action"])
    st.warning("Human review required. No final compliance decision is made.")
    with st.expander("Limited evidence checks and review metadata"):
        st.json(output)
        st.caption("Rule-based checks are limited; the source hash is not immutable audit storage.")


if __name__ == "__main__":
    main()
