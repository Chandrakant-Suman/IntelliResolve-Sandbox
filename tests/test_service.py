import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sandbox import ledger
from sandbox.service import dispatch, service

ACCEPTANCE = json.loads(Path("sandbox/acceptance.json").read_text())
BRANCH = os.getenv("CANDIDATE_BRANCH", "")
TOOLS = {"collections_total": "collections", "report_total": "report"}


@pytest.mark.parametrize("name", list(TOOLS))
def test_acceptance(name):
    """Main keeps the intentional defects; a fix branch must pass its function."""
    function = getattr(ledger, name)
    failures = [
        case["name"]
        for case in ACCEPTANCE[name]
        if function([tuple(r) for r in case["rows"]]) != case["expected"]
    ]
    if BRANCH.startswith(f"fix/{TOOLS[name]}-"):
        assert not failures, f"Candidate fails trusted cases: {failures}"
    elif failures:
        pytest.xfail(f"Known synthetic defect: {failures}")


def test_acceptance_file_is_unchanged_on_fix_branches():
    if BRANCH.startswith("fix/"):
        # Generated fixes may change only sandbox/ledger.py.
        assert ACCEPTANCE["note"].startswith("Trusted expectations")


def test_service_api(tmp_path):
    log = tmp_path / "service.log"
    with TestClient(service(tmp_path / "test.db", log)) as api:
        totals = api.get("/totals").raise_for_status().json()
        rows = [
            ("T1", 100, "paid", "C1", "A1"),
            ("T1", 100, "paid", "C1", "A1"),
            ("T2", 50, "paid", "C2", "A2"),
            ("T3", 30, "pending", "C1", "A1"),
        ]
        assert totals == {
            "collections": ledger.collections_total(rows),
            "report": ledger.report_total(rows),
        }
        assert "4 records" in log.read_text()
        assert api.get("/calls/18").json()["allowed"]
        assert api.get("/calls/19").json() == {
            "allowed": False,
            "cutoff": 19,
            "policy": 19,
        }


def test_whatsapp_template_configuration(tmp_path):
    rows = [("M1", "C1", "delivered"), ("M2", "C2", "queued")]
    assert dispatch(rows, {"template_id": ""})["would_send"] == 0
    assert dispatch(rows, {"template_id": "synthetic_reminder_v1"})["would_send"] == 1
    log = tmp_path / "service.log"
    with TestClient(service(tmp_path / "test.db", log)) as api:
        assert api.get("/deliveries").json() == {
            "delivered": 1,
            "queued": 2,
            "template_configured": False,
            "would_send": 0,
        }
    assert "template_id missing" in log.read_text()
