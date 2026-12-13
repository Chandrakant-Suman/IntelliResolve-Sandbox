# IntelliResolve Sandbox

[![Sandbox CI](https://github.com/Chandrakant-Suman/IntelliResolve-Sandbox/actions/workflows/ci.yml/badge.svg)](https://github.com/Chandrakant-Suman/IntelliResolve-Sandbox/actions/workflows/ci.yml)

This repository contains the synthetic application investigated by [IntelliResolve](https://github.com/Chandrakant-Suman/IntelliResolve). There are no production connections. Each test starts a disposable SQLite ledger and a local FastAPI service.

## Reproduce the discrepancy

With Python 3.12, run `python -m pip install -r requirements.txt` and `python -m pytest -q`. The paid strategy counts T1 twice and displays 250. The distinct paid ledger total is 150. A separate report includes 30 pending and totals 280. The calling policy blocks calls from 19:00.

## Reproduce the delivery issue

The synthetic WhatsApp configuration in sandbox/whatsapp.json has an empty template_id. GET /deliveries reports 2 queued messages that a dispatch pass would not send, and the log records `skipped: template_id missing`. This is an intentional configuration fault. IntelliResolve reports it for an admin and never edits configuration itself.

## Review a proposed fix

On a fix/collections-* branch the approved strategy file sandbox/collections.mode must contain unique. CI requires the candidate API to return 150 while preserving the other fixtures. The original paid strategy is tested independently. The reversal case remains unresolved.

The runtime opens draft pull requests only. Inspect the diff and CI before deciding whether to merge. Never place production credentials, private records or application secrets here. The workflow has read-only repository access. No deployment or merge job runs.
