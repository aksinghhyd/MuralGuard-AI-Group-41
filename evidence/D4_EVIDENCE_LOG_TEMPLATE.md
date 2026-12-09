# MuralGuard AI — D4 Test Evidence Log

**Course:** BITS Pilani WILP — Conversational AI  
**Project:** MuralGuard AI — Public-Mural Conservation and Materials-Approval Coordinator  
**Group:** 41  
**Evidence date:** 09 December 2026  
**Test framework:** pytest  
**Python environment shown in terminal:** Python 3.11.18  
**Result shown in the submitted terminal screenshot:** **65 passed in 2.46s**

---

## 1. Purpose and scope

This log records the Phase I D4 test evidence for the MuralGuard AI prototype. The prototype uses synthetic project records and configured rules to support mural-record retrieval, material-compatibility checks, treatment proposals, approval tracking and treatment-prerequisite evaluation.

The application is a workflow decision-support prototype. Its outputs are not conservation certification, professional material advice, or authorization to carry out physical restoration.

## 2. Overall automated test result

The full test run shown in `D4-04_full_pytest_run_65_passed.png` reports:

```text
collected 65 items
...
65 passed in 2.46s
```

Therefore, the correct full-suite result for this run is **65 passed**, not 59. The 65 tests include the D4 acceptance tests and the module-level tests visible in the terminal output.

A separate focused treatment-manager run shown earlier in the project conversation reported 15 tests passed. That focused run is not the same as the full-suite run documented here.

## 3. D4 acceptance scenarios and edge cases

The full-suite terminal screenshot visibly lists the following D4 acceptance tests as passed:

| ID | Test name | Expected behavior represented by test | Recorded result |
|---|---|---|---|
| D4-S01 | `test_d4_scenario_01_retrieve_mural_record` | Retrieve a registered mural record. | PASSED |
| D4-S02 | `test_d4_scenario_02_list_murals` | List registered murals. | PASSED |
| D4-S03 | `test_d4_scenario_03_compatible_material_check` | Report a documented compatible material rule. | PASSED |
| D4-S04 | `test_d4_scenario_04_incompatible_material_check` | Report an incompatible material rule without presenting it as approved. | PASSED |
| D4-S05 | `test_d4_scenario_05_register_mural` | Register a mural through the conversational workflow. | PASSED |
| D4-S06 | `test_d4_scenario_06_create_treatment_and_keep_pending_status` | Create a treatment proposal and retain pending-validation status. | PASSED |
| D4-S07 | `test_d4_scenario_07_evaluation_blocks_missing_prerequisites` | Block treatment progression when mandatory prerequisites are missing. | PASSED |
| D4-S08 | `test_d4_scenario_08_context_retained_without_repeating_mural_id` | Retain conversational context so a previously identified mural need not be repeated. | PASSED |
| D4-E01 | `test_d4_edge_01_invalid_registration_condition` | Handle an invalid mural-condition value safely. | PASSED |
| D4-E02 | `test_d4_edge_02_unknown_treatment_does_not_claim_success` | Avoid claiming success when a treatment identifier is unknown. | PASSED |
| D4-E03 | `test_d4_edge_03_empty_message_is_handled_without_crash` | Handle an empty message without crashing. | PASSED |
| D4-E04 | `test_d4_edge_04_unknown_mural_does_not_crash` | Handle an unknown mural without crashing. | PASSED |
| D4-E05 | `test_d4_edge_05_invalid_approval_status_does_not_create_approval` | Reject an invalid approval status without creating an approval record. | PASSED |

**Acceptance-test count visible in the terminal:** 13 (8 scenarios and 5 edge cases).  
**Full test-suite count:** 65.

## 4. Manual application evidence

The following screenshots were captured from the running Streamlit application at `localhost:8502`. They document the visible application behavior; the automated test results are recorded separately above.

| Evidence file | What it shows | Relevance |
|---|---|---|
| `D4-01_application_help_and_supported_functions.png` | Application landing view, scope disclaimer, help response and supported commands. | Demonstrates the conversational interface and advertised Phase I functions. |
| `D4-02_compatible_and_incompatible_material_checks.png` | A compatible limewash rule and an incompatible acrylic-paint rule for mural M-101, including synthetic rationale/source references. | Demonstrates that the interface distinguishes compatible from incompatible documented rules. |
| `D4-03_mural_retrieval_context_and_unknown_records.png` | Retrieval of M-101, a follow-up question about its condition, and graceful responses for unknown mural/treatment identifiers. | Demonstrates record retrieval, contextual follow-up and unknown-record handling. |
| `D4-04_full_pytest_run_65_passed.png` | Full `pytest -v` terminal output, showing 65 collected and 65 passed. | Primary evidence for the overall automated test result and visible D4 test names. |
| `D4-05_git_commit_and_push.png` | Git staging, commit, and successful push output for the D4 test/evidence changes. | Supports traceability of the recorded implementation changes in version control. |

## 5. Observed application outputs

### 5.1 Material compatibility

The application returned:
- **COMPATIBLE** for limewash on M-101's recorded `lime_plaster` surface, with the displayed synthetic source reference `SYNTHETIC-REF-COMP-001`.
- **INCOMPATIBLE** for acrylic paint on the same surface, with the displayed synthetic source reference `SYNTHETIC-REF-COMP-002`.

The UI explicitly identifies these as synthetic-data decision-support results, not conservation certification. These observations are documented in `D4-02_compatible_and_incompatible_material_checks.png`.

### 5.2 Mural retrieval and conversation context

The application retrieved the synthetic record for **Heritage Village Mural (M-101)** and displayed its location, surface, recorded condition and description. A subsequent question, “tell me about its condition”, returned the same mural's details without requiring the mural ID again. This is visible in `D4-03_mural_retrieval_context_and_unknown_records.png`.

### 5.3 Unknown records

The interface displayed a not-found response for mural `M-999` and treatment `987654`, rather than reporting either lookup as successful. This behavior is visible in `D4-03_mural_retrieval_context_and_unknown_records.png`.

## 6. Test execution and reproduction

From the project root, activate the project environment and run:

```bash
conda activate muralguard
pytest -v
```

To run only the D4 acceptance tests:

```bash
pytest -v tests/test_d4_acceptance.py
```

To run the treatment-manager tests:

```bash
pytest -v tests/test_treatment_manager.py
```

The recorded full-suite result in this log is the result shown in the supplied screenshot. Re-run the commands on the final submitted repository and update this log if the result changes.

## 7. Limitations and interpretation

1. The database records and compatibility rules shown in the screenshots are synthetic demonstration data.
2. A rule result only reflects the configured dataset; it does not establish real-world material suitability.
3. The application does not replace conservation-specialist inspection, approval or professional judgment.
4. Screenshots document the visible prototype and terminal output at the time of capture. They do not independently establish the correctness of every possible input.
5. The full-suite result is a software test result, not evidence of field validation or production readiness.

## 8. Evidence index

Store the five PNG files listed in Section 4 in the project's `evidence/` directory. Keep this Markdown file as:

```text
evidence/D4_EVIDENCE_LOG_TEMPLATE.md
```

Before final submission, verify that the screenshots are included in the Git repository, the test suite still passes from a clean checkout, and the report's D4 claims match the actual final test output.
