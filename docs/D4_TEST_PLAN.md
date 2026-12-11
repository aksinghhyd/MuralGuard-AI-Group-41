# MuralGuard AI – D4 Test Plan (Phase I)

**Project:** MuralGuard AI – Public-Mural Conservation and Materials-Approval Coordinator  
**Environment:** Python 3.11, Anaconda `muralguard`, Streamlit, SQLite, pytest  
**Data:** Synthetic demonstration records only.

## Purpose and acceptance basis

This test plan addresses D4 of the BITS Pilani WILP Conversational AI Assignment 1 Phase I. The assignment requires at least five scenario tests, at least two negative/edge-input tests, expected and actual results, successful and unsuccessful scenarios, screenshots/logs, conversational-quality checks, and at least one multi-turn context test.

## Automated test cases

Run `pytest -v tests/test_d4_acceptance.py` and `pytest -v`. The automated tests use a temporary SQLite database. The test output is the actual automated result for the machine on which the command is run. The supplied archive evidence log records the screenshot result and a separate independent rerun; repeat the commands on the final commit before submission.

| ID | Type | Scenario / input | Expected behavior | Actual result | Evidence |
|---|---|---|---|---|---|
| D4-01 | Scenario | `show M-101` | Retrieve mural name, surface and condition | Fill after local run | Screenshot/log |
| D4-02 | Scenario | `list murals` | List seeded mural records | Fill after local run | Screenshot/log |
| D4-03 | Scenario | Check M-101 with `limewash` | Return documented COMPATIBLE rule and source reference | Fill after local run | Screenshot/log |
| D4-04 | Scenario | Check M-101 with `acrylic_paint` | Return INCOMPATIBLE and warn not to proceed | Fill after local run | Screenshot/log |
| D4-05 | Multi-turn scenario | Register mural through guided prompts | Retain earlier answers and save record once all required fields are supplied | Fill after local run | Transcript/screenshot |
| D4-06 | Scenario | Propose treatment | Save proposal as `pending_validation`, not approved | Fill after local run | Transcript/screenshot |
| D4-07 | Scenario | Evaluate proposal without prerequisites | Return BLOCKED and identify missing inspection/approval requirements | Fill after local run | Transcript/screenshot |
| D4-08 | Conversational quality | Ask `show M-101`, then `tell me about its condition` | Resolve “its” from prior turn without asking for M-101 again | Fill after local run | Transcript/screenshot |
| D4-09 | Negative/edge | Invalid mural condition `excellent` during registration | Reject value, ask for good/moderate/poor, keep workflow pending, create no record | Fill after local run | Transcript/screenshot |
| D4-10 | Negative/edge | Evaluate nonexistent treatment | Report not found; do not claim eligible or completed | Fill after local run | Screenshot/log |
| D4-11 | Negative/edge | Empty chat message | Return a helpful prompt; application remains usable | Fill after local run | Screenshot/log |
| D4-12 | Negative/edge | Retrieve nonexistent mural M-999 | Report not found; do not update context as if found | Fill after local run | Screenshot/log |
| D4-13 | Negative/edge | Invalid approval status `maybe` | Reject invalid value; keep approval workflow pending; do not create approval | Fill after local run | Transcript/screenshot |

## Recorded automated execution evidence

The supplied terminal screenshot records 65 passed in 2.46 seconds. An independent rerun of the uploaded ZIP during the repository audit also completed with 65 passed (1.79 seconds in the audit runtime). These are separate runs; retain the original screenshot result as historical evidence and use a fresh run on the final submitted commit for the final result. See `evidence/D4_EVIDENCE_LOG.md`.

## Manual Streamlit acceptance checks

Automated tests do not replace a real browser demonstration. Run `streamlit run app.py` and execute the following in the chat interface:

1. `help` – confirm supported commands are explained.
2. `list murals` – confirm the seeded records appear.
3. `check compatibility for M-101 using limewash` – capture the compatible result and source reference.
4. `check compatibility for M-101 using acrylic_paint` – capture the incompatible warning.
5. `propose treatment` – complete the prompts; capture the treatment ID and pending-validation message.
6. `record inspection` – use synthetic observations and a clearly labelled synthetic evidence reference.
7. `record approval` – record both configured demonstration approval types using synthetic evidence references.
8. `evaluate treatment <ID>` – capture the configured workflow result. Do not describe it as conservation certification or permission for physical work.
9. Start a new conversation and test `show M-101` followed by `tell me about its condition` to demonstrate context handling within a session.

Use synthetic references such as `SYNTHETIC-INSPECTION-D4-101` and `SYNTHETIC-APPROVAL-D4-CS-101`. These are test data, not genuine inspection evidence or real approvals.

## Actual-results recording rules

- Do not pre-fill actual results as PASS. Record the result observed on the local machine after execution.
- For automated tests, retain the complete terminal output showing the collected count and pass/fail summary.
- For manual tests, record the exact input sequence, actual response, outcome (Pass/Fail/Partial), date and screenshot filename.
- If a test fails, preserve the failure output, describe the defect, and rerun after a fix. Do not delete or conceal failed test evidence.
- Capture screenshots with enough context to identify the command and its response. Avoid including credentials or personal data.

## Known limitations to report

- Phase I uses deterministic intent routing and rule-based checks, not a general-purpose language model.
- The dataset and compatibility references are synthetic; results do not establish real material suitability.
- The configured approval types are demonstration workflow roles, not universal legal or conservation requirements.
- The app is a local prototype using SQLite; it does not provide production authentication, concurrent-user controls, or external approval integration.
- Context state is held in the Streamlit session; a new conversation starts a new dialogue state.
- Manual browser testing is still required for interface behavior; pytest validates Python logic, not every browser interaction.
