"""Exercise the offline demo without a live model."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from streamlit_app import run_demo, load_kyc_case


def test_offline_demo():
    case = load_kyc_case(str(ROOT / "data" / "kyc_case_001.json"))
    metrics, output = run_demo(case)
    assert metrics["volume_variance_chf"] == 750000
    assert metrics["volume_variance_pct"] == 150
    assert metrics["unexpected_countries"] == ["Turkey"]
    assert output["kyc_review"]["human_review_required"] is True
    assert output["review_metadata"]["generation_mode"] == "deterministic_demo"
    assert output["review_metadata"]["model_used"] == "none"
    assert output["evidence_validation"]["human_review_required"] is True
