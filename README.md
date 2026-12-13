# IntelliResolve Sandbox

[![Sandbox CI](https://github.com/Chandrakant-Suman/IntelliResolve-Sandbox/actions/workflows/ci.yml/badge.svg)](https://github.com/Chandrakant-Suman/IntelliResolve-Sandbox/actions/workflows/ci.yml)

This repository contains the synthetic application investigated by [IntelliResolve](https://github.com/Chandrakant-Suman/IntelliResolve). There are no production connections. Each test starts a disposable SQLite ledger and a local FastAPI service.

## Reproduce the discrepancy

With Python 3.12, run `python -m pip install -r requirements.txt` and `python -m pytest -q`. sandbox/ledger.py contains two intentional defects. collections_total counts the repeated transaction T1 twice and returns 250, while the distinct paid ledger total is 150. report_total also includes the 30 pending and returns 280, and it has no rule for reversed payments. The calling policy blocks calls from 19:00. On main the acceptance tests mark these defects as expected failures.

## Reproduce the delivery issue

The synthetic WhatsApp configuration in sandbox/whatsapp.json has an empty template_id. GET /deliveries reports 2 queued messages that a dispatch pass would not send, and the log records `skipped: template_id missing`. This is an intentional configuration fault. IntelliResolve reports it for an admin and never edits configuration itself.

## Review a proposed fix

IntelliResolve generates replacement code for one function in sandbox/ledger.py, tests it in an isolated process and, after human approval, opens a draft PR from a fix/collections-* or fix/report-* branch. On those branches CI requires that function to pass every trusted case in sandbox/acceptance.json. A generated fix may change only sandbox/ledger.py; review any change to the acceptance file as a red flag. Formatting of the generated function is not enforced by CI because the runtime may not have a formatter; review it with the diff.

The runtime opens draft pull requests only. Inspect the diff and CI before deciding whether to merge. Never place production credentials, private records or application secrets here. The workflow has read-only repository access. No deployment or merge job runs.
