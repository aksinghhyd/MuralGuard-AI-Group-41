MURALGUARD AI – STAGE 5: TESTING AND EVIDENCE
BITS Pilani WILP | Conversational AI | Assignment 1 Phase I | Group 41

FILES
- tests/test_d4_acceptance.py: D4 acceptance tests (five or more scenarios and negative/edge cases).
- docs/D4_TEST_PLAN.md: test plan, expected behaviors, manual Streamlit acceptance sequence and limitations.
- evidence/D4_EVIDENCE_LOG_TEMPLATE.md: template for recording actual results and evidence filenames.

INSTALL / RUN (Anaconda Prompt)
1. conda activate muralguard
2. cd "C:\Users\aksin\Downloads\Conversational AI\Assignment 1_Group 41_11 Dec"
3. pytest -v tests/test_d4_acceptance.py
4. pytest -v
5. streamlit run app.py

IMPORTANT
- The new tests use a temporary SQLite database; they do not overwrite data/muralguard.db.
- Record actual local results. Do not assume the development workspace's results are your local results.
- D4 requires screenshots/logs and actual expected-versus-observed outcomes. Automated tests alone are not sufficient.
- Use synthetic records and evidence references only. Do not represent synthetic data as real inspection evidence or approval.
- If any test fails, retain the failure output, diagnose and fix it, then rerun and document the result.
