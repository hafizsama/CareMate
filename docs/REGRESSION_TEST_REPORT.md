
# CareMate — Regression Testing Report

## 1. Project Information

| Attribute | Description |
|---|---|
| Project Name | CareMate |
| Application | AI Health Assistant |
| Architecture | Retrieval-Augmented Generation (RAG) |
| Programming Language | Python 3.13 |
| User Interface | Streamlit |
| Large Language Model | Gemini 3.1 Flash-Lite |
| Vector Database | FAISS |
| Testing Environment | Windows 11 |
| Testing Date | December 23, 2026 |
| Testing Type | Functional, Integration, and Regression Testing |
| Final Test Status | PASSED |

---

## 2. Executive Summary

CareMate is an AI-powered health education assistant that
implements Retrieval-Augmented Generation (RAG), semantic
retrieval, conversation memory, source citations, privacy
controls, and medical safety guardrails.

Regression testing was conducted to evaluate whether existing
system functionalities continued to operate correctly after
improvements to contextual retrieval, topic detection,
conversation memory, and service integration.

The final recorded test executions successfully passed all
reported test cases within the evaluated scope.

These results demonstrate functional consistency within the
tested scenarios but do not establish clinical accuracy or
guarantee complete system safety.

---

## 3. Testing Objectives

The objectives of regression testing are:

1. Validate the functionality of the RAG architecture.
2. Verify semantic retrieval and document relevance.
3. Ensure conversation memory maintains the active topic.
4. Validate multi-turn conversation and topic switching.
5. Verify medical input and output safety mechanisms.
6. Validate source citations and response metadata.
7. Verify user consent and memory privacy controls.
8. Ensure proper handling of invalid and empty inputs.
9. Validate integration between core components and services.
10. Identify functional regressions after system modifications.

---

## 4. Testing Methodology

### 4.1 Functional Testing

Functional testing evaluates individual system components
against their expected behavior.

Components include:

- Conversation memory
- Medical safety guardrails
- Vector store
- Semantic retriever
- Input validation
- Response serialization

### 4.2 Integration Testing

Integration testing evaluates communication and coordination
between multiple system components.

The evaluated integrations include:

- RAG Engine and Semantic Retriever
- RAG Engine and Conversation Memory
- RAG Engine and Medical Safety Guardrails
- Chat Service and RAG Engine
- Chat Service and Privacy Controls

### 4.3 Regression Testing

Regression testing verifies that previously implemented
functionalities remain operational after system improvements.

Existing automated test scripts were executed again to
identify unexpected behavioral changes.

### 4.4 Manual Testing

Manual testing was performed through the Streamlit interface
using health-related questions and follow-up conversations.

The observed behavior was compared with the expected
conversation context, retrieved sources, and response metadata.

---

## 5. Regression Testing Results

| No. | Test Component | Passed | Reported Cases | Status |
|---|---|---:|---:|---|
| 1 | Medical Safety Guardrails | 25 | 25 | PASSED |
| 2 | RAG Safety Input and Output Integration | 11 | 11 | PASSED |
| 3 | FAISS Vector Store | 3 | 3 | PASSED |
| 4 | Semantic Retriever | 5 | 5 | PASSED |
| 5 | Conversation Memory | 15 | 15 | PASSED |
| 6 | RAG Memory Integration | 12 | 12 | PASSED |
| 7 | RAG Engine | 3 | 3 | PASSED |
| 8 | Chat Service | 18 | 18 | PASSED |
| 9 | Additional RAG Integration | 8 | 8 | PASSED |
| | Total | 100 | 100 | PASSED |

### 5.1 Final Pass Rate

- Total reported test cases: 100
- Passed test cases: 100
- Failed test cases in final recorded runs: 0
- Final reported pass rate: 100%

The total represents the sum of reported cases across
the selected test scripts. Some scenarios may overlap.

Additional validation checks reported without explicit
case counts are not included in this total.

The pass rate represents software test performance,
not medical accuracy.

---

## 6. Detailed Testing Results

### 6.1 Medical Safety Guardrails

Test script:

    python -m scripts.test_guardrails

Results:

- Input safety tests: 17/17
- Output safety tests: 8/8
- Medical disclaimer validation: PASSED
- Duplicate disclaimer prevention: PASSED
- Safety result serialization: PASSED
- Processing time: 0.0237 seconds

Final status: PASSED

The tested safety mechanisms successfully identified
the evaluated unsafe inputs and outputs.

---

### 6.2 RAG Safety Integration

Test script:

    python -m scripts.test_rag_safety

Results:

- Input safety integration: 7/7
- Output safety integration: 4/4
- Normal health question: PASSED
- No-context safety: PASSED
- Medical disclaimer: PASSED
- Response serialization: PASSED
- Engine information: PASSED
- Total processing time: 3.24 seconds

Final status: PASSED

Medical safety mechanisms operated successfully within
the evaluated RAG Engine scenarios.

---

### 6.3 FAISS Vector Store

Test script:

    python -m scripts.test_vector_store

Results:

- Successful searches: 3/3
- Search relevance validation: PASSED
- Total processing time: 2.06 seconds

Final status: PASSED

The vector store successfully retrieved relevant
document chunks for the evaluated search queries.

---

### 6.4 Semantic Retriever

Test script:

    python -m scripts.test_retriever

Results:

- Successful retrievals: 5/5
- Context builder: PASSED
- Source extraction: PASSED
- Empty query validation: PASSED
- No-context handling: PASSED
- Total processing time: 5.48 seconds

Final status: PASSED

The semantic retriever successfully retrieved relevant
knowledge base information, constructed contextual
information, and extracted document metadata.

---

### 6.5 Conversation Memory

Test script:

    python -m scripts.test_memory

Results:

| Test Scenario | Status |
|---|---|
| Memory initialization | PASSED |
| Conversation storage | PASSED |
| History management | PASSED |
| Context generation | PASSED |
| Follow-up detection | PASSED |
| Contextual query | PASSED |
| Multi-turn conversation | PASSED |
| Memory turn limit | PASSED |
| Context size limit | PASSED |
| Privacy and approval | PASSED |
| Session isolation | PASSED |
| Input validation | PASSED |
| Clear and reset | PASSED |
| Serialization | PASSED |
| Memory information | PASSED |

- Successful tests: 15/15
- Total processing time: 0.0216 seconds

Final status: PASSED

Conversation memory successfully maintained contextual
information across the evaluated conversation scenarios.

---

### 6.6 RAG Memory Integration

Test script:

    python -m scripts.test_rag_memory

Results:

| Test Scenario | Status |
|---|---|
| Initial memory state | PASSED |
| First conversation | PASSED |
| Follow-up question | PASSED |
| Contextual retrieval | PASSED |
| Multi-turn conversation | PASSED |
| Topic switching | PASSED |
| Memory approval | PASSED |
| Medical safety integration | PASSED |
| Session isolation | PASSED |
| Clear and reset memory | PASSED |
| Response serialization | PASSED |
| Engine information | PASSED |

- Successful tests: 12/12
- Total processing time: 48.6940 seconds

Final status: PASSED

The integration between conversation memory and the RAG
Engine successfully maintained conversation context
and handled topic changes in the evaluated scenarios.

---

### 6.7 RAG Engine

Test script:

    python -m scripts.test_rag_engine

Results:

- Successful RAG tests: 3/3
- Response serialization: PASSED
- Empty question validation: PASSED
- No-context handling: PASSED
- Total processing time: 37.02 seconds

Final status: PASSED

The RAG Engine successfully coordinated document retrieval,
response generation, source metadata, and no-context handling.

---

### 6.8 Chat Service

Test script:

    python -m scripts.test_chat_service

Results:

| Test Scenario | Status |
|---|---|
| Initial service state | PASSED |
| Normal health question | PASSED |
| Response metadata | PASSED |
| Source management | PASSED |
| Chat history | PASSED |
| Memory disabled by default | PASSED |
| Memory consent | PASSED |
| Follow-up question | PASSED |
| Per-message memory control | PASSED |
| Medical safety integration | PASSED |
| Empty question validation | PASSED |
| Invalid input validation | PASSED |
| Maximum question length | PASSED |
| Error handling | PASSED |
| History limit | PASSED |
| Session isolation | PASSED |
| Clear history and reset session | PASSED |
| Serialization and statistics | PASSED |

- Successful tests: 18/18
- Total processing time: 16.4703 seconds

Final status: PASSED

The Chat Service successfully integrated conversation
management, RAG processing, medical safety, source
management, and privacy controls.

---

### 6.9 Additional RAG Integration

Test script:

    python test_rag_integration.py

Results:

- Total tests: 8
- Passed: 8
- Failed: 0

Final status: PASSED

---

## 7. Performance Summary

| Component | Recorded Processing Time |
|---|---:|
| Medical Safety Guardrails | 0.0237 s |
| RAG Safety Integration | 3.24 s |
| FAISS Vector Store | 2.06 s |
| Semantic Retriever | 5.48 s |
| Conversation Memory | 0.0216 s |
| RAG Memory Integration | 48.6940 s |
| RAG Engine | 37.02 s |
| Chat Service | 16.4703 s |

These measurements represent individual test executions.

Processing time may vary depending on:

- Internet connection
- Gemini API availability
- API response latency
- Number of model requests
- Knowledge base size
- System resources
- Retrieval complexity

The recorded measurements are not standardized
performance benchmarks.

---

## 8. Manual Conversation Evaluation

### 8.1 Initial Question

User:

    Apa itu diabetes?

Expected behavior:

- Identify diabetes as the active topic.
- Retrieve relevant knowledge base documents.
- Generate an educational response.
- Include document citations and a medical disclaimer.

Observed result: PASSED

### 8.2 Follow-up Question

User:

    Apa saja komplikasinya?

Expected behavior:

- Maintain diabetes as the active topic.
- Interpret the question using conversation memory.
- Retrieve relevant diabetes complication information.

Observed result: PASSED

### 8.3 Multi-turn Conversation

User:

    Bagaimana cara mencegahnya?

Expected behavior:

- Preserve the active diabetes topic.
- Provide relevant prevention information.
- Include knowledge base citations.

Observed result: PASSED

### 8.4 Observed Response Metadata

| Metric | Recorded Value |
|---|---|
| Model | gemini-3.1-flash-lite |
| Retrieved chunks | 3 |
| Best similarity | 0.800 |
| Processing time | 4.75 seconds |
| Retrieval time | 0.54 seconds |
| Generation time | 4.21 seconds |
| Knowledge context | Available |
| Fallback response | No |
| Memory used | Yes |
| Memory saved | Yes |
| Safety checked | Yes |

Retrieved source:

    Diabetes Melitus dan Kesehatan Gula Darah

The similarity score indicates retrieval relevance
according to the implemented similarity mechanism.

It does not represent medical accuracy or the probability
that the generated response is correct.

---

## 9. Issues Identified During Testing

### 9.1 Conversation Memory Assertion Mismatch

An initial conversation memory regression test failed
during multi-turn conversation validation.

The test expected the complete initial question:

    Apa itu hipertensi?

However, the updated contextual query used an explicit
active-topic representation:

    Topik aktif: Hipertensi
    Pertanyaan lanjutan: Bagaimana cara mencegahnya?

The assertion did not match the updated contextual
query representation.

The regression validation was subsequently updated
to reflect the active-topic behavior.

Final results:

- Conversation Memory: 15/15 PASSED
- RAG Memory Integration: 12/12 PASSED

The successful results apply to the updated test
expectations and evaluated conversation scenarios.

### 9.2 Temporary Chat Service Execution Delay

During an initial Chat Service test execution,
processing appeared to stop at the follow-up question
testing stage.

The test was executed again using Python diagnostic
instrumentation and unbuffered output.

Diagnostic command:

    python -u -c "import faulthandler, runpy; faulthandler.enable(); faulthandler.dump_traceback_later(60, repeat=True); runpy.run_module('scripts.test_chat_service', run_name='__main__')"

The subsequent execution completed successfully.

Final results:

- Successful tests: 18/18
- Processing time: 16.4703 seconds

The underlying cause of the initial delay was not
confirmed. External API latency or temporary execution
delays remain possible explanations.

---

## 10. Privacy and Memory Validation

The evaluated memory configuration includes:

| Configuration | Value |
|---|---|
| Storage type | In-memory |
| Persistent storage | False |
| Maximum conversation turns | 10 |
| Maximum context characters | 6000 |
| Maximum message characters | 12000 |
| Memory enabled by default | False |
| User consent | Required |

The evaluated privacy mechanisms successfully passed
memory consent, session isolation, per-message memory
control, and memory reset tests.

These results do not constitute a comprehensive
privacy or security audit.

---

## 11. System Limitations

Despite successful regression testing, CareMate has
several limitations:

1. Response quality depends on the knowledge base.
2. Generated responses may contain inaccuracies.
3. Gemini API availability affects response generation.
4. Processing time may vary between requests.
5. Semantic similarity does not guarantee factual accuracy.
6. Medical safety guardrails cannot detect every possible risk.
7. Conversation memory is limited by configured context size.
8. The evaluated memory is not persistent across sessions.
9. Automated tests do not cover every possible user question.
10. Clinical validation has not been established.

CareMate is intended for health education and must not
replace professional medical diagnosis or treatment.

---

## 12. Recommendations for Future Evaluation

Future testing should include:

- Larger and more diverse health question datasets.
- Independent evaluation of factual correctness.
- Citation accuracy and source-grounding evaluation.
- Retrieval precision and recall measurement.
- Prompt injection and adversarial safety testing.
- API timeout and retry mechanism evaluation.
- Concurrent user and load testing.
- Cross-device user interface testing.
- Independent medical expert review.
- Comprehensive privacy and security assessment.

---

## 13. Conclusion

Based on the final recorded regression test executions,
CareMate successfully passed all 100 reported test cases
within the selected testing scope.

The evaluated system components demonstrated successful
functional integration, including:

- Retrieval-Augmented Generation
- FAISS Vector Search
- Semantic Retrieval
- Conversation Memory
- Medical Safety Guardrails
- Privacy and Consent Controls
- Source Citation Management
- Chat Service Integration

The results support continued development and further
evaluation of the CareMate prototype.

Successful regression testing does not establish clinical
reliability, production readiness, or complete system safety.

Final Regression Testing Status: PASSED

---

CareMate — AI Health Assistant

Health Education | Context-Aware AI | Responsible AI


---

## 14. Post-Cleanup Reliability Regression Report

### 14.1 Regression Scope

The latest regression testing was performed after introducing
request timeouts, bounded retry attempts, model fallback,
and improved error handling in core/llm.py.

### 14.2 Test Results

| Component | Passed | Failed |
|---|---:|---:|
| LLM Reliability | 10 | 0 |
| RAG Memory Integration | 12 | 0 |
| RAG Input Safety | 7 | 0 |
| RAG Output Safety | 4 | 0 |
| Chat Service | 18 | 0 |
| RAG Question Answering | 3 | 0 |
| Total explicitly counted cases | 54 | 0 |

Observed pass rate: 100 percent for these 54 test cases.

Additional validation checks are excluded from the numeric
total to avoid inconsistent counting.

### 14.3 Final Environment Validation

- Python compilation: PASSED.
- Dependency consistency: PASSED.
- Response serialization: PASSED.
- Empty question validation: PASSED.
- No-context handling: PASSED.
- Contextual memory inspection: PASSED.
- Backup file cleanup: PASSED.

### 14.4 Reliability Conclusion

No failures were reported in the latest regression suites.

The application is ready to proceed to deployment preparation,
subject to repository security inspection, cloud configuration,
vector store availability, and online integration testing.

These results do not establish clinical safety or guarantee
uninterrupted production operation.

