
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
POLICY_FILE = PROJECT_ROOT / "bankmind_synthetic_dataset" / "bank_policies.json"


def load_policies() -> list[dict]:
    if not POLICY_FILE.exists():
        raise FileNotFoundError(f"Policy file not found: {POLICY_FILE}")

    with POLICY_FILE.open("r", encoding="utf-8") as file:
        policies = json.load(file)

    if not isinstance(policies, list):
        raise ValueError("Policy dataset must contain a JSON list.")

    required_fields = {"policy_id", "topic", "title", "content"}

    for policy in policies:
        missing = required_fields - policy.keys()
        if missing:
            raise ValueError(
                f"Policy {policy.get('policy_id', 'unknown')} is missing: {missing}"
            )

    return policies
