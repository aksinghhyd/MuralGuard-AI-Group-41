MURALGUARD AI - STAGE 4 CONVERSATIONAL ENGINE
BITS Pilani WILP | Conversational AI | Assignment 1 Phase I | Group 41

FILES IN THIS STAGE 4 PACKAGE
- app.py: replaces the initial Streamlit placeholder chat application.
- src/conversation_manager.py: deterministic intent routing, guided multi-turn workflows, context and chat-history persistence.
- src/inspection_manager.py: saves inspection observations and evidence references.
- src/seed_data.py: adds idempotent synthetic mural, material and compatibility-rule data.
- tests/test_conversation_manager.py: conversation integration and edge-case tests.

IMPORTANT
- Back up your existing files before replacing them.
- Do not replace database.py, mural_manager.py, material_validator.py, approval_manager.py or treatment_manager.py.
- The app initializes the database and inserts synthetic demo murals/materials/rules on startup. Inserts are idempotent.
- No synthetic inspection or approval records are inserted automatically. Record them through the chat so treatment eligibility is not falsely shown as satisfied.
- The default required approval types are conservation_specialist and project_authority, as configured in src/treatment_manager.py.
- All data is synthetic. The application is not a conservation certification tool and does not authorize physical restoration.

INSTALL / RUN (Anaconda Prompt)
1. Activate your existing environment:
   conda activate muralguard
2. Change to the project folder:
   cd "C:\Users\aksin\Downloads\Conversational AI\Assignment 1_Group 41_11 Dec"
3. Install project dependencies if not already installed:
   pip install -r requirements.txt
4. Initialize and seed the local database:
   python -m src.seed_data
5. Run the complete test suite:
   pytest -v
6. Launch the app:
   streamlit run app.py

CHAT COMMANDS TO DEMONSTRATE
- help
- list murals
- show M-101
- check compatibility for M-101 using limewash
- check compatibility for M-101 using acrylic_paint
- register mural                 (guided multi-turn registration)
- propose treatment              (guided multi-turn treatment proposal)
- record inspection              (guided inspection/evidence capture)
- record approval                (guided approval/evidence capture)
- show approvals for treatment 1
- evaluate treatment 1

SUGGESTED END-TO-END DEMONSTRATION
1. list murals
2. check compatibility for M-101 using limewash
3. propose treatment; answer the prompts with M-101, limewash, surface consolidation
4. record inspection; answer M-101, synthetic inspection observations, SYNTHETIC-INSPECTION-101
5. record approval; answer treatment number, conservation_specialist, approved, SYNTHETIC-APPROVAL-CS-101
6. record approval again for the same treatment using project_authority, approved, SYNTHETIC-APPROVAL-PA-101
7. evaluate treatment <ID>

Expected: treatment eligibility is determined by the existing deterministic treatment_manager.py checks. The demonstration references are synthetic and do not represent real conservation evidence or real approvals.

TESTING
Run `pytest -v` from the project root. The Stage 4 development workspace passed all 52 tests (the existing 37 tests plus 15 new conversation tests) at the time this package was prepared. Run the tests on your own machine and use your actual output as assignment evidence.
