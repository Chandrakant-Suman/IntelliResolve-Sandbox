import os
from pathlib import Path

from fastapi.testclient import TestClient

from sandbox.service import dispatch, service, total


def test_baseline_and_fix():
    rows = [
        ("T1", 100, "paid"),
        ("T1", 100, "paid"),
        ("T2", 50, "paid"),
        ("T3", 30, "pending"),
    ]
    assert total(rows, "paid") == 250
    assert total(rows, "unique") == 150
    assert total([("T1", 10, "paid"), ("T2", 10, "paid")], "unique") == 20


def test_candidate_api(tmp_path):
    mode = Path("sandbox/collections.mode").read_text().strip()
    assert mode in {"paid", "unique"}
    if os.getenv("CANDIDATE_BRANCH", "").startswith("fix/collections-"):
        assert mode == "unique"
    log = tmp_path / "service.log"
    with TestClient(service(tmp_path / "test.db", log)) as api:
        totals = api.get("/totals").raise_for_status().json()
        assert totals == {
            "collections": 150 if mode == "unique" else 250,
            "report": 280,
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
