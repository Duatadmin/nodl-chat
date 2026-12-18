"""The time basis in a check-in must survive chat validation and re-encoding."""

import base64
import json
from pathlib import Path
from runpy import run_path

import pytest

# Load the pure schema without importing the Django views package.
SCHEMA = run_path(str(Path(__file__).parents[1] / "api" / "views" / "card_schemas.py"))


@pytest.mark.parametrize("basis", [None, False, True])
def test_checkin_remaining_time_basis(basis: bool | None) -> None:
    card = {
        "task_id": "t",
        "workspace_id": "w",
        "rule": "status",
        "question": "How much work remains?",
        "checkin_id": "c",
        "status": "responded",
        "response": "on_track",
        "remaining_days": 2,
    }
    if basis is not None:
        card["after_shift"] = basis
    comment = SCHEMA["encode_card"]("checkin", card)
    raw = comment.removeprefix(SCHEMA["NODL_CARD_PREFIX"]).removesuffix(SCHEMA["NODL_CARD_SUFFIX"])
    payload = json.loads(base64.urlsafe_b64decode(raw))["payload"]
    assert payload["remaining_days"] == 2
    assert payload["after_shift"] is bool(basis)
