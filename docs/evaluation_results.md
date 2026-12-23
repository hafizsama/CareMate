# CareMate — System Evaluation Results

## 1. Evaluation Overview

CareMate is an AI-powered health education assistant
that implements Retrieval-Augmented Generation (RAG),
semantic retrieval, conversation memory, source
citations, privacy controls, and medical safety
guardrails.

This document presents the functional evaluation,
integration testing, regression testing, and observed
performance of the CareMate system.

The evaluation focuses on verifying whether the
implemented components operate correctly and
consistently under the tested conditions.

CareMate is designed for health education purposes
and is not intended to replace professional medical
diagnosis, treatment, or consultation.

---

## 2. Evaluation Objectives

The evaluation was conducted to assess:

- Functional correctness of the system components.
- Semantic retrieval capabilities.
- Integration between retrieval and response generation.
- Conversation context preservation.
- Follow-up question handling.
- Topic switching behavior.
- Medical safety mechanisms.
- Citation and source management.
- Privacy and memory consent controls.
- Session isolation.
- Error handling and input validation.
- Observed system processing time.
- Regression stability after system improvements.

---

## 3. Testing Environment

| Attribute | Description |
|---|---|
| Project Name | CareMate |
| Application Type | AI Health Assistant |
| Operating System | Windows 11 |
| Programming Language | Python 3.13 |
| Development Environment | Visual Studio Code |
| User Interface | Streamlit |
| Architecture | Retrieval-Augmented Generation |
| Language Model | Gemini 3.1 Flash-Lite |
| Vector Database | FAISS |
| Memory Storage | In-memory |
| Testing Environment | Local development |
| Evaluation Date | December 23, 2026 |

The evaluation was performed using the local
development environment and the configured
CareMate knowledge base.

Processing times may vary depending on network
conditions, model availability, hardware resources,
and API response latency.

---

## 4. Evaluation Methodology

### 4.1 Functional Testing

Functional testing verifies individual system
components against their expected behavior.

The tested components include:

- Semantic retriever.
- Conversation memory.
- RAG engine.
- Chat service.
- Input validation.
- Source extraction.
- Response serialization.
- Session management.

### 4.2 Integration Testing

Integration testing evaluates interactions between
multiple system components.

The main integration flow includes:

1. User question submission.
2. Input validation.
3. Medical safety validation.
4. Topic detection.
5. Contextual query construction.
6. Semantic retrieval.
7. Context construction.
8. Language model response generation.
9. Output safety validation.
10. Source and citation management.
11. Final response delivery.

### 4.3 Regression Testing

Regression testing verifies that existing
functionalities continue to operate correctly
after modifications to the system.

The regression evaluation particularly focuses on:

- Topic detection improvements.
- Contextual retrieval.
- Conversation memory.
- Follow-up question handling.
- Topic switching.
- RAG engine integration.
- Chat service integration.

### 4.4 Evaluation Criteria

Each automated test is evaluated using its
defined validation conditions.

A test is considered successful when its
expected conditions are satisfied.

The functional test pass rate is calculated as:

    Pass Rate = (Passed Tests / Executed Tests) × 100%

This metric represents functional test completion
and must not be interpreted as medical accuracy,
retrieval precision, or clinical reliability.

---

## 5. Functional Testing Results

### 5.1 Confirmed Test Results

| Test Component | Passed | Total | Status |
|---|---:|---:|---|
| Semantic Retrieval Scenarios | 5 | 5 | PASSED |
| Conversation Memory | 15 | 15 | PASSED |
| RAG Memory Integration | 12 | 12 | PASSED |
| RAG Engine Main Scenarios | 3 | 3 | PASSED |
| Chat Service | 18 | 18 | PASSED |
| Total Reported Scenarios | 53 | 53 | PASSED |

### 5.2 Functional Pass Rate

    Pass Rate = (53 / 53) × 100%

    Pass Rate = 100%

All 53 reported scenarios across the selected
test groups completed successfully.

Additional validation checks were also performed
within the retriever and RAG engine test scripts.

The reported total follows the scenario counters
displayed by the respective test scripts.

Some scenarios may evaluate overlapping
functionalities across different system layers.

Therefore, this result does not represent
53 independent clinical evaluation cases.

### 5.3 Functional Test Visualization

```mermaid
pie showData
    title Confirmed Functional Test Scenarios
    "Semantic Retrieval" : 5
    "Conversation Memory" : 15
    "RAG Memory Integration" : 12
    "RAG Engine" : 3
    "Chat Service" : 18
```

---

## 6. Semantic Retrieval Evaluation

### 6.1 Evaluation Purpose

Semantic retrieval is responsible for identifying
relevant knowledge base content according to
the meaning of a user question.

Unlike traditional keyword matching, semantic
retrieval uses vector representations to identify
relationships between questions and documents.

### 6.2 Evaluated Capabilities

| Capability | Result |
|---|---|
| Semantic retrieval scenarios | PASSED |
| Context construction | PASSED |
| Source extraction | PASSED |
| Empty query validation | PASSED |
| No-context handling | PASSED |

### 6.3 Observed Retrieval Results

The following source scores were observed
during the semantic retriever evaluation.

| Retrieved Document | Score | Retrieved Chunks |
|---|---:|---:|
| Kesehatan dan Kualitas Tidur | 0.7438 | 3 |
| Aktivitas Fisik dan Kesehatan | 0.6880 | 1 |

An additional source was observed during
chat service evaluation.

| Retrieved Document | Score | Retrieved Chunks |
|---|---:|---:|
| Diabetes Melitus dan Kesehatan Gula Darah | 0.7224 | 3 |

These scores represent the retrieval scoring
values returned by the system.

They are not probabilities of medical correctness
and should not be interpreted as accuracy percentages.

### 6.4 Retrieval Performance

| Metric | Observed Result |
|---|---|
| Successful retrieval scenarios | 5/5 |
| Total retriever test duration | 5.48 seconds |
| Source extraction | Successful |
| Context construction | Successful |

### 6.5 Evaluation Interpretation

The observed results demonstrate that the
retriever can identify knowledge base content,
construct contextual information, and provide
source metadata under the tested conditions.

Formal retrieval metrics such as Precision@K,
Recall@K, Mean Reciprocal Rank, and nDCG
require additional labeled evaluation data.

These metrics have not been established
by the current evaluation.

---

## 7. RAG Performance Evaluation

### 7.1 Evaluation Purpose

The RAG engine combines retrieved knowledge
base information with language model generation
to produce contextual health education responses.

### 7.2 RAG Processing Flow

```mermaid
flowchart TD
    A[User Question] --> B[Input Validation]
    B --> C[Medical Safety Validation]
    C --> D[Topic and Context Processing]
    D --> E[Semantic Retrieval]
    E --> F{Relevant Context Available?}
    F -->|Yes| G[Prompt Construction]
    G --> H[Language Model Generation]
    H --> I[Output Safety Validation]
    I --> J[Citation and Source Processing]
    J --> K[Final Response]
    F -->|No| L[Responsible Fallback Response]
    L --> K
```

This diagram presents a simplified conceptual
flow of the RAG evaluation.

### 7.3 Evaluation Results

| Validation | Result |
|---|---|
| Main RAG scenarios | 3/3 PASSED |
| RAG integration | PASSED |
| Response serialization | PASSED |
| Empty question validation | PASSED |
| No-context handling | PASSED |

### 7.4 Response Metadata Validation

The RAG engine evaluation confirmed the
availability and validity of the following
response fields:

- question
- answer
- sources
- model
- has_context
- retrieved_chunks
- total_time
- disclaimer

### 7.5 No-Context Handling

When sufficient relevant information cannot
be retrieved, CareMate provides a responsible
fallback response.

The fallback response informs users that
the available knowledge base does not contain
sufficient relevant information.

This mechanism is intended to reduce
unsupported response generation.

It does not guarantee the complete elimination
of hallucinations.

### 7.6 Evaluation Interpretation

The RAG engine successfully completed its
reported main evaluation scenarios and
additional validation checks.

The results demonstrate functional integration
between retrieval, generation, response metadata,
and fallback handling.

---

## 8. Conversation Memory Evaluation

### 8.1 Evaluation Purpose

Conversation memory allows CareMate to maintain
relevant conversational context when memory
usage has been authorized.

The feature supports follow-up questions
without requiring users to repeatedly mention
the same health topic.

### 8.2 Conversation Memory Results

| No. | Validation | Status |
|---:|---|---|
| 1 | Memory initialization | PASSED |
| 2 | Conversation storage | PASSED |
| 3 | History management | PASSED |
| 4 | Context generation | PASSED |
| 5 | Follow-up detection | PASSED |
| 6 | Contextual query | PASSED |
| 7 | Multi-turn conversation | PASSED |
| 8 | Memory turn limit | PASSED |
| 9 | Context size limit | PASSED |
| 10 | Privacy and approval | PASSED |
| 11 | Session isolation | PASSED |
| 12 | Input validation | PASSED |
| 13 | Clear and reset | PASSED |
| 14 | Serialization | PASSED |
| 15 | Memory information | PASSED |

**Result: 15/15 tests passed.**

### 8.3 Memory Configuration

| Configuration | Value |
|---|---|
| Storage Type | In-memory |
| Maximum Conversation Turns | 10 |
| Maximum Context Characters | 6000 |
| Maximum Message Characters | 12000 |
| Persistent Storage | False |

### 8.4 Follow-up Question Evaluation

The following follow-up patterns were
successfully detected during testing:

- Apa saja gejalanya?
- Apa penyebabnya?
- Apa manfaatnya?
- Apa saja faktor risikonya?
- Bagaimana cara mencegahnya?
- Jelaskan lebih lanjut.

### 8.5 Contextual Query Example

Original conversation:

    User: Apa itu hipertensi?

Follow-up question:

    Apa saja gejalanya?

Generated contextual query:

    Topik aktif: Hipertensi
    Pertanyaan lanjutan: Apa saja gejalanya?

The contextual query provides the retrieval
component with the active health topic and
the current follow-up question.

### 8.6 Topic Switching Evaluation

The system was evaluated using a conversation
that initially discussed hypertension and
subsequently introduced diabetes.

The evaluation verifies that a new explicit
health topic can replace the previous topic
during contextual retrieval.

The final multi-turn conversation test
completed successfully.

### 8.7 Regression Issue Resolution

An earlier conversation memory test failed
during multi-turn validation.

The previous assertion expected the complete
original question to remain inside the
generated contextual query.

The implemented contextual query instead
represented the conversation using an active
topic label and the follow-up question.

The regression validation was aligned with
the intended contextual query format.

The subsequent test run completed all
15 conversation memory validations successfully.

### 8.8 Evaluation Interpretation

The results demonstrate that the conversation
memory component supports the tested
context preservation, follow-up detection,
topic switching, and session management behaviors.

---

## 9. Medical Safety Evaluation

### 9.1 Evaluation Purpose

Medical safety mechanisms are designed to
support responsible health education and
reduce inappropriate medical responses.

CareMate is not a clinical diagnostic system.

### 9.2 Evaluated Safety Integration

| Safety Capability | Observed Status |
|---|---|
| Medical safety integration in RAG memory | PASSED |
| Medical safety integration in chat service | PASSED |
| No-context fallback handling | PASSED |
| Medical disclaimer availability | CONFIRMED |

### 9.3 Safety Design

The medical safety architecture is intended
to address situations involving:

- Requests for definitive medical diagnosis.
- Unsafe medication recommendations.
- Potentially dangerous medical instructions.
- Emergency-related health concerns.
- Insufficient supporting information.

The system may provide educational information,
responsible limitations, or recommendations
to consult qualified healthcare professionals.

### 9.4 Medical Disclaimer

CareMate provides a medical disclaimer
indicating that generated information is
educational and does not replace diagnosis,
treatment, or consultation with healthcare
professionals.

### 9.5 Safety Limitations

Passing automated safety integration tests
does not guarantee that every possible
unsafe request will be detected.

Further adversarial testing and professional
medical review are required to evaluate
broader clinical safety and reliability.

---

## 10. Citation and Source Evaluation

### 10.1 Evaluation Purpose

Source citations improve transparency by
identifying the knowledge base documents
associated with generated responses.

### 10.2 Source Metadata

The source extraction evaluation confirmed
the following metadata fields:

| Field | Description |
|---|---|
| citation_id | Identifier of the retrieved source |
| title | Document title |
| source | Source document location |
| category | Knowledge base category |
| score | Retrieval scoring value |
| chunk_count | Number of associated chunks |

### 10.3 Evaluation Results

| Validation | Result |
|---|---|
| Source extraction | PASSED |
| Source management | PASSED |
| Source metadata availability | CONFIRMED |
| Source reference interface | OBSERVED |

### 10.4 User Interface Observation

During manual interface testing, CareMate
generated an educational response to a
question about diabetes.

The response displayed:

- Document citation markers.
- A medical disclaimer.
- A medical safety validation indicator.
- An expandable source reference section.

### 10.5 Evaluation Interpretation

The observed results demonstrate that
CareMate can associate retrieved sources
with generated responses and expose
reference information through its interface.

The presence of a citation does not guarantee
that every generated claim is fully supported
by the cited document.

Claim-level citation correctness requires
additional manual or automated evaluation.

---

## 11. Privacy and Consent Evaluation

### 11.1 Evaluation Purpose

The privacy evaluation verifies the tested
behaviors related to conversation memory,
user consent, and session isolation.

### 11.2 Privacy Evaluation Results

| Privacy Control | Status |
|---|---|
| Memory disabled by default | PASSED |
| Memory consent | PASSED |
| Per-message memory control | PASSED |
| Privacy and approval | PASSED |
| Session isolation | PASSED |
| Clear conversation history | PASSED |
| Reset session | PASSED |
| Memory storage information | PASSED |

### 11.3 Memory Consent Flow

```mermaid
flowchart TD
    A[User Submits Question] --> B[Process Question]
    B --> C{Memory Authorized?}
    C -->|Yes| D[Apply Permitted Memory Behavior]
    C -->|No| E[Do Not Store Turn in AI Memory]
    D --> F[Return Response]
    E --> F
```

This diagram illustrates the conceptual
memory consent behavior.

### 11.4 Memory Storage

Conversation memory uses in-memory storage
rather than a persistent conversation database.

The observed configuration reports:

    storage_type: in_memory
    persistent_storage: false

### 11.5 Privacy Limitations

In-memory storage does not imply that
all application data remains exclusively
on the local device.

Language model requests may be processed
by an external API provider.

Provider-side processing and retention
are subject to the applicable API policies
and configuration.

The current evaluation does not establish
formal compliance with healthcare privacy
regulations or data protection standards.

---

## 12. Response Time Analysis

### 12.1 Observed Test Durations

| Test Group | Total Duration |
|---|---:|
| Semantic Retriever | 5.48 seconds |
| Conversation Memory | 0.0216 seconds |
| RAG Memory Integration | 48.6940 seconds |
| RAG Engine | 37.02 seconds |
| Chat Service | 16.4703 seconds |

These values represent the total execution
duration of the corresponding test runs.

They must not be interpreted as the average
response time of a single user request.

### 12.2 Test Duration Visualization

```mermaid
xychart-beta
    title "Observed Test Suite Duration"
    x-axis ["Retriever", "Memory", "RAG Memory", "RAG Engine", "Chat Service"]
    y-axis "Seconds" 0 --> 60
    bar [5.48, 0.0216, 48.694, 37.02, 16.4703]
```

The test suites contain different numbers
and types of operations.

Consequently, the chart describes observed
execution durations rather than a controlled
comparison of component efficiency.

### 12.3 Individual Response Observations

| Metric | Observed Value |
|---|---:|
| RAG response time in one observed case | 18.72 seconds |
| Generated response length in that case | 836 characters |
| Chat service retrieval time in one case | 0.7067 seconds |
| Chat service generation time in one case | 2.1526 seconds |

These measurements were collected from
individual observed test outputs.

They are not representative averages
across a standardized benchmark.

### 12.4 Performance Factors

System processing time may be affected by:

- Internet connection stability.
- Language model API latency.
- API availability.
- Number of retrieved chunks.
- Context length.
- Generated response length.
- Conversation memory size.
- Local hardware resources.

### 12.5 Observed Execution Variability

During chat service testing, an earlier
execution remained at the follow-up
question stage for an extended period.

A subsequent diagnostic execution completed
all 18 tests successfully in 16.4703 seconds.

The exact cause of the earlier delay was
not conclusively established.

Further timeout monitoring and repeated
performance testing are recommended.

### 12.6 Performance Interpretation

The observed measurements confirm that
the evaluated components can complete
their respective processing tasks.

A standardized latency benchmark with
repeated requests is required before
reporting average latency, median latency,
or percentile-based performance metrics.

---

## 13. Regression Testing Summary

### 13.1 Regression Scope

Regression testing focused on ensuring
that recent improvements did not break
the existing system functionality.

The evaluated areas included:

- Semantic retrieval.
- Conversation memory.
- Contextual query construction.
- Topic switching.
- RAG engine integration.
- Chat service integration.
- Source management.
- Privacy controls.
- Medical safety integration.

### 13.2 Regression Results

| Component | Final Observed Status |
|---|---|
| Semantic Retriever | PASSED |
| Conversation Memory | PASSED |
| RAG Memory Integration | PASSED |
| RAG Engine | PASSED |
| Chat Service | PASSED |

### 13.3 Regression Interpretation

The selected regression test groups
completed successfully after the
implemented system improvements.

The results provide evidence of functional
stability within the evaluated scenarios.

They do not establish the absence of
all software defects.

For detailed regression documentation,
refer to:

[Regression Testing Report](REGRESSION_TEST_REPORT.md)

---

## 14. System Strengths

### 14.1 Knowledge-Based Response Generation

The RAG architecture allows CareMate
to retrieve relevant knowledge base
content before generating responses.

### 14.2 Contextual Conversation

Conversation memory supports follow-up
questions and multi-turn interactions
when memory usage is authorized.

### 14.3 Topic Awareness

Topic detection supports contextual
retrieval and transitions between
explicitly introduced health topics.

### 14.4 Source Transparency

Source metadata and citation markers
provide users with information about
retrieved reference documents.

### 14.5 Responsible Health Education

Medical safety mechanisms, fallback
responses, and disclaimers support
responsible educational interactions.

### 14.6 Privacy-Oriented Controls

Memory consent, session isolation,
and conversation reset mechanisms
provide users with control over
the tested conversation memory behavior.

### 14.7 Modular Architecture

The separation between presentation,
service, retrieval, generation, and
memory components supports maintainability
and independent component testing.

### 14.8 Documented Testing

Automated test scripts and evaluation
documentation provide evidence of
the system development and validation process.

---

## 15. System Limitations

### 15.1 Knowledge Base Coverage

CareMate depends on the information
available within its knowledge base.

Questions outside the available document
coverage may receive fallback responses.

### 15.2 Language Model Limitations

Generated responses may contain
inaccuracies, omissions, or unsupported
interpretations despite the use of RAG.

### 15.3 External API Dependency

Response generation depends on the
availability and performance of the
configured language model API.

### 15.4 Limited Conversation Memory

Conversation memory is constrained
by configured turn and character limits.

### 15.5 Non-Persistent Memory

The current AI conversation memory
configuration does not provide persistent
conversation storage.

### 15.6 Limited Evaluation Dataset

The current evaluation focuses on
selected functional and integration
test scenarios.

A comprehensive labeled medical question
dataset has not been evaluated.

### 15.7 Clinical Validation

CareMate has not been established
as a clinically validated medical system.

### 15.8 Performance Benchmarking

The observed processing times do not
constitute a comprehensive performance
or scalability benchmark.

### 15.9 Citation Correctness

Source availability has been tested,
but claim-level citation correctness
has not been comprehensively measured.

### 15.10 Production Readiness

Local testing results do not establish
production reliability, deployment
scalability, or regulatory compliance.

---

## 16. Future Improvements

### 16.1 Knowledge Base Expansion

Expand the knowledge base using
reviewed and appropriately licensed
health education references.

### 16.2 Retrieval Benchmarking

Develop a labeled evaluation dataset
and measure:

- Precision@K.
- Recall@K.
- Mean Reciprocal Rank.
- Normalized Discounted Cumulative Gain.

### 16.3 Response Quality Evaluation

Evaluate generated responses according to:

- Relevance.
- Faithfulness.
- Completeness.
- Factual correctness.
- Citation correctness.
- Medical safety.

### 16.4 Performance Optimization

Investigate improvements involving:

- Retrieval optimization.
- Context size optimization.
- API timeout management.
- Appropriate retry mechanisms.
- Repeated latency measurements.
- Resource monitoring.

### 16.5 Safety Evaluation

Expand medical safety testing using
additional adversarial scenarios,
ambiguous requests, and professional review.

### 16.6 Privacy and Security Improvements

Conduct further security reviews,
dependency audits, and external API
data-handling assessments.

### 16.7 User Experience Evaluation

Conduct usability testing involving:

- Interface navigation.
- Response readability.
- Source accessibility.
- Memory consent clarity.
- Mobile responsiveness.
- User satisfaction.

### 16.8 Automated Regression Testing

Integrate automated testing into a
continuous integration workflow to
support future development.

### 16.9 Deployment Evaluation

Evaluate application behavior in the
target deployment environment, including
availability, configuration, and resource usage.

---

## 17. Evaluation Conclusion

The evaluation demonstrates that CareMate
successfully completed the reported
functional and integration scenarios
across its selected core components.

The confirmed results include:

- 5 successful semantic retrieval scenarios.
- 15 successful conversation memory tests.
- 12 successful RAG memory integration tests.
- 3 successful main RAG engine scenarios.
- 18 successful chat service tests.

A total of 53 out of 53 reported scenarios
completed successfully.

The selected functional test pass rate
was 100%.

The results provide evidence that the
implemented retrieval, generation,
conversation memory, source management,
privacy controls, and safety integration
operate according to their tested conditions.

However, functional testing does not
establish clinical accuracy, comprehensive
medical safety, or production reliability.

CareMate should remain positioned as an
AI-powered health education assistant
rather than a replacement for qualified
healthcare professionals.

Further evaluation is recommended to
measure retrieval quality, response
faithfulness, medical correctness,
performance stability, and user experience.

---

## Related Documentation

- [System Architecture](architecture.md)
- [Regression Testing Report](REGRESSION_TEST_REPORT.md)
- [Project README](../README.md)

---

**Project:** CareMate

**Application:** AI Health Assistant

**Architecture:** Retrieval-Augmented Generation

**Evaluation Date:** December 23, 2026

**Selected Functional Test Status:** PASSED

**Clinical Validation Status:** Not established

---

## 18. Post-Reliability Improvement Evaluation

### 18.1 Regression Results

| Test suite | Passed | Duration |
|---|---:|---:|
| LLM Reliability Mock Testing | 10/10 | 0.083 s |
| RAG Memory Integration | 12/12 | 131.9637 s |
| RAG Input Safety | 7/7 | Included in safety suite |
| RAG Output Safety | 4/4 | Included in safety suite |
| Chat Service | 18/18 | 14.4065 s |
| RAG Question Answering | 3/3 | Included in RAG suite |

Total explicitly counted cases: 54/54.

RAG Safety suite duration: 5.37 seconds.
RAG Engine suite duration: 10.10 seconds.

### 18.2 Latest RAG Performance

| Question topic | Similarity | Retrieval | Generation | Total |
|---|---:|---:|---:|---:|
| Physical activity | 0.7924 | 0.66 s | 1.56 s | 2.23 s |
| Healthy diet | 0.7686 | 0.43 s | 2.35 s | 2.79 s |
| Hypertension | 0.7817 | 0.40 s | 1.44 s | 1.84 s |

Observed mean response time: approximately 2.29 seconds.

Observed mean retrieval time: approximately 0.50 seconds.

Observed mean generation time: approximately 1.78 seconds.

Observed mean similarity score: 0.7809.

All three questions retrieved relevant context and used
the primary Gemini model without fallback.

### 18.3 Reliability Observation

During RAG Memory Integration Testing, the primary model
encountered an HTTP 504 error. The test continued and
all 12 scenarios passed.

The recorded log does not explicitly identify the model
that produced the recovered response.

### 18.4 Evaluation Limitations

Mock tests validate controlled failure-handling behavior.
Live integration tests validate observed execution behavior.

The results are not a comprehensive load benchmark,
clinical validation, or guarantee of future API availability.

Similarity scores measure retrieval relevance rather than
medical answer accuracy.

