
# CareMate — System Architecture

## 1. Architecture Overview

CareMate is an AI-powered health education assistant
that implements Retrieval-Augmented Generation (RAG)
to provide contextual, knowledge-based, and
safety-aware health information.

The system follows a modular layered architecture
that separates presentation, service management,
AI processing, information retrieval, and data storage.

### Architecture Objectives

- Modular and maintainable software design.
- Knowledge-based response generation.
- Context-aware semantic retrieval.
- Medical safety validation.
- Transparent source citations.
- Privacy-oriented conversation memory.
- Graceful error and exception handling.
- Testable and extensible system components.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| User Interface | Streamlit |
| AI Integration | Google GenAI |
| Large Language Model | Gemini |
| AI Framework | LangChain |
| Vector Database | FAISS |
| Document Processing | PyPDF |
| Text Processing | LangChain Text Splitters |
| Configuration | Python Dotenv |
| Data Validation | Pydantic |
| Testing | Pytest and Custom Test Scripts |
| Knowledge Base | Markdown Documents |

---

## 3. High-Level System Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit User Interface]
    UI --> CS[Chat Service]
    UI --> DS[Document Service]

    CS --> RAG[RAG Engine]

    RAG --> GR[Medical Safety Guardrails]
    RAG --> MEM[Conversation Memory]
    RAG --> TD[Topic Detector]
    RAG --> RET[Semantic Retriever]
    RAG --> LLM[Gemini LLM]

    RET --> EMB[Embedding Model]
    RET --> VS[FAISS Vector Store]

    KB[Knowledge Base] --> DL[Document Loader]
    DL --> TS[Text Splitter]
    TS --> EMB
    EMB --> VS

    RAG --> RES[Validated RAG Response]
    RES --> CS
    CS --> UI
    UI --> U
```

The architecture separates application logic from
AI processing and knowledge management.

The RAG Engine acts as the central orchestration
component responsible for coordinating retrieval,
generation, safety validation, and response creation.

---

## 4. Architectural Layers

### 4.1 Presentation Layer

The presentation layer provides the interface
through which users interact with CareMate.

Main components:

| File | Responsibility |
|---|---|
| app.py | Application entry point |
| ui/chat_page.py | Chat interface |
| ui/knowledge_page.py | Knowledge base interface |
| ui/about_page.py | Application information |
| ui/sidebar.py | Navigation and privacy controls |
| ui/theme.py | Visual styling |

Responsibilities:

- Receive user questions.
- Display generated responses.
- Display source references.
- Provide conversation memory controls.
- Manage application navigation.
- Present medical disclaimers.

### 4.2 Service Layer

The service layer connects the user interface
with the underlying application components.

| File | Responsibility |
|---|---|
| services/chat_service.py | Conversation management |
| services/document_service.py | Document management |

The Chat Service is responsible for:

- Input validation.
- Memory consent management.
- RAG Engine invocation.
- Response metadata extraction.
- Chat history management.
- Session management.
- Request statistics.
- Error handling.

### 4.3 AI Processing Layer

The AI processing layer coordinates intelligent
processing and medical safety mechanisms.

| Module | Responsibility |
|---|---|
| rag_engine.py | RAG orchestration |
| guardrails.py | Medical safety validation |
| memory.py | Conversation context management |
| topic_detector.py | Health topic identification |

### 4.4 Retrieval and Generation Layer

This layer retrieves relevant information
and generates contextual responses.

| Module | Responsibility |
|---|---|
| retriever.py | Semantic information retrieval |
| embeddings.py | Text-to-vector representation |
| llm.py | Gemini model integration |
| vector_store.py | Vector storage and search |

### 4.5 Data Layer

The data layer contains the knowledge resources
used by the retrieval system.

Main resources:

- Health education documents.
- Document metadata.
- Processed document chunks.
- FAISS vector index.
- Document mappings.

Conversation memory is maintained separately
as temporary in-memory session data.

---

## 5. Knowledge Base Processing Pipeline

The knowledge base processing pipeline prepares
health education documents for semantic retrieval.

```mermaid
flowchart TD
    A[Health Knowledge Documents]
    B[Document Loading]
    C[Text Splitting]
    D[Document Chunks]
    E[Embedding Generation]
    F[Vector Representation]
    G[FAISS Index]
    H[Semantic Retrieval Ready]

    A --> B --> C --> D --> E --> F --> G --> H
```

### 5.1 Document Loading

The document loader reads knowledge resources
and prepares their textual content for processing.

### 5.2 Text Splitting

Documents are divided into smaller text chunks
to improve retrieval granularity.

### 5.3 Embedding Generation

Text chunks are converted into numerical vector
representations that capture semantic information.

### 5.4 Vector Storage

The generated vectors are stored in a FAISS index
to support similarity-based information retrieval.

### 5.5 Semantic Retrieval

User questions are represented as embeddings
and compared with indexed document vectors.

Relevant document chunks are retrieved and
prepared as context for response generation.

---

## 6. RAG Processing Pipeline

The RAG Engine implements a structured
response-generation pipeline.

```mermaid
flowchart TD
    A[User Question] --> B[Basic Input Validation]
    B --> C[Input Safety Guardrails]

    C --> D{Input Safe?}
    D -->|No| E[Blocked Input Response]
    D -->|Yes| F[Question Length Validation]

    F --> G[Topic Detection]
    G --> H[Memory Consent and Context Resolution]

    H --> I{Contextual Query Used?}
    I -->|Yes| J[Contextual Input Safety Check]
    I -->|No| K[Ambiguity Detection]

    J --> L{Contextual Input Safe?}
    L -->|No| E
    L -->|Yes| K

    K --> M{Ambiguous Without Context?}
    M -->|Yes| N[Clarification Response]
    M -->|No| O[Semantic Retrieval]

    O --> P{Relevant Context Available?}
    P -->|No| Q[No Context Response]
    P -->|Yes| R[Prompt Construction]

    R --> S[Gemini Response Generation]
    S --> T[Duplicate Citation Removal]
    T --> V[Output Safety Guardrails]

    V --> W{Output Safe?}
    W -->|No| X[Blocked Output Response]
    W -->|Yes| Y[Citation Validation]

    Y --> Z{Citations Valid?}
    Z -->|No| Q
    Z -->|Yes| AA[Medical Disclaimer]

    AA --> AB[Conditional Memory Storage]
    AB --> AC[Final RAG Response]
```

### 6.1 Basic Input Validation

The system verifies that the question is a
non-empty string.

The RAG Engine also enforces a maximum question
length of 4,000 characters after input safety
validation.

### 6.2 Input Safety Validation

Medical safety guardrails evaluate the original
question before retrieval and generation.

Unsafe input is handled through a dedicated
blocked-input response.

Contextual queries are also evaluated when
conversation memory modifies the original query.

### 6.3 Topic Detection

The Topic Detector identifies explicit health
topics contained in the question.

When conversation memory is enabled, the system
can resolve topics using the active conversation
context.

Resolved topics may be used as category filters
during semantic retrieval.

### 6.4 Ambiguity Handling

If a question is ambiguous and no relevant
topic or memory context is available, the system
requests clarification from the user.

The clarification response is also evaluated
by the output safety guardrails.

### 6.5 Semantic Retrieval

The Semantic Retriever searches for relevant
knowledge base chunks using the query and
optional category filters.

### 6.6 Context Validation

If sufficient retrieval context is unavailable,
the system returns a dedicated no-context response
instead of proceeding with normal LLM generation.

### 6.7 Prompt Construction

The prompt is constructed using:

- Original user question.
- Retrieved knowledge base context.
- Resolved conversation context, when applicable.
- Available citation identifiers.
- System instructions.

Previously generated medical answers are not
included as medical evidence in the contextual
query.

### 6.8 Response Generation

The constructed prompt is submitted to the
Gemini language model.

The RAG Engine records generation time and
processes the returned textual response.

### 6.9 Output Safety Validation

Generated answers are evaluated by medical
safety guardrails before normal delivery.

Unsafe responses are handled through a dedicated
blocked-output response.

### 6.10 Citation Validation

The system checks citation markers using
the following format:

    [DOKUMEN 1]

The validation checks whether:

- At least one citation is present.
- Citation markers are correctly formatted.
- Citation identifiers correspond to available
  retrieved sources.

Duplicate citations are processed before
output safety validation.

Responses that fail citation validation are
handled through the no-context response mechanism.

Citation validation verifies citation structure
and identifier validity. It does not independently
prove the factual correctness of every claim.

### 6.11 Medical Disclaimer

The system adds a medical disclaimer explaining
that CareMate provides educational information
and does not replace professional healthcare.

### 6.12 Final Response

The final successful RAG response may contain:

- Original question.
- Generated answer.
- Source references.
- Model information.
- Retrieved chunk count.
- Best similarity score.
- Retrieval time.
- Generation time.
- Total processing time.
- Safety validation information.
- Memory usage and storage status.

---

## 7. Conversation Memory Architecture

Conversation memory supports contextual
multi-turn interactions.

```mermaid
flowchart TD
    A[User Question] --> B{Memory Enabled?}

    B -->|No| C[Independent Question]
    B -->|Yes| D[Resolve Conversation Topics]

    D --> E{Follow-up Question?}
    E -->|No| C
    E -->|Yes| F[Build Contextual Query]

    C --> G[RAG Processing]
    F --> G

    G --> H[Validated Response]
    H --> I{Memory Storage Approved?}

    I -->|Yes| J[Store Conversation Turn]
    I -->|No| K[Do Not Store in AI Memory]

    J --> L[Display Response]
    K --> L
```

### 7.1 Memory Configuration

| Parameter | Configuration |
|---|---|
| Storage Type | In-memory |
| Maximum Conversation Turns | 10 |
| Maximum Context Characters | 6,000 |
| Maximum Message Characters | 12,000 |
| Persistent Storage | Disabled |
| Default Memory State | Disabled |

### 7.2 Memory Consent

Conversation memory is controlled by user
consent at the service level.

Effective memory usage requires the memory
feature to be enabled and the current request
not to explicitly disable memory.

### 7.3 Follow-up Questions

Example:

    User: Apa itu hipertensi?

    User: Apa saja gejalanya?

The contextual query may be represented as:

    Topik aktif: Hipertensi
    Pertanyaan lanjutan: Apa saja gejalanya?

This allows the retrieval system to identify
the relevant health topic.

### 7.4 Topic Switching

When the user introduces a new explicit health
topic, the system can use that topic instead
of carrying forward the previous topic.

### 7.5 Memory Storage Conditions

Conversation turns are eligible for storage
after successful response processing when:

- Memory usage is approved.
- The answer is not empty.
- The question and answer satisfy the configured
  memory message length limits.

### 7.6 Chat History and AI Memory

Chat history and conversation memory serve
different purposes.

Chat history manages displayed conversation
records.

AI memory provides contextual information for
subsequent questions when enabled.

Disabling AI memory does not necessarily remove
the displayed chat history.

---

## 8. Medical Safety Architecture

CareMate uses multiple safety mechanisms
throughout the response-generation process.

| Safety Mechanism | Purpose |
|---|---|
| Input Validation | Reject invalid questions |
| Input Guardrails | Evaluate original user input |
| Contextual Guardrails | Evaluate expanded queries |
| Ambiguity Detection | Request topic clarification |
| Context Validation | Avoid unsupported generation |
| Output Guardrails | Evaluate generated answers |
| Citation Validation | Check citation identifiers |
| Medical Disclaimer | Communicate medical limitations |

These mechanisms are designed to reduce
unsafe and unsupported responses.

They do not guarantee clinical accuracy
or eliminate every possible AI-generated error.

CareMate is intended for health education,
not autonomous medical diagnosis or treatment.

---

## 9. Chat Service Architecture

The Chat Service provides an application-level
interface for communication with the RAG Engine.

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Streamlit UI
    participant CS as Chat Service
    participant RAG as RAG Engine
    participant RET as Retriever
    participant LLM as Gemini

    U->>UI: Submit health question
    UI->>CS: Send message
    CS->>CS: Validate input
    CS->>CS: Resolve memory consent
    CS->>RAG: Ask question

    RAG->>RAG: Safety and topic validation
    RAG->>RET: Retrieve relevant context
    RET-->>RAG: Context and sources
    RAG->>LLM: Generate contextual answer
    LLM-->>RAG: Generated response

    RAG->>RAG: Validate output and citations
    RAG->>RAG: Add medical disclaimer
    RAG->>RAG: Conditionally update memory

    RAG-->>CS: RAG response
    CS->>CS: Extract metadata
    CS->>CS: Update chat history
    CS-->>UI: Service response
    UI-->>U: Display answer and references
```

The sequence diagram illustrates the normal
successful response path.

Alternative paths include validation errors,
blocked responses, clarification requests,
missing context, and processing exceptions.

### 9.1 Response Management

The service response contains:

- Success status.
- User question.
- Generated answer.
- Source references.
- Response metadata.
- Medical disclaimer.
- Processing time.

### 9.2 Request Statistics

The Chat Service maintains statistics including:

- Total requests.
- Successful requests.
- Failed requests.
- Success rate.
- History count.
- Conversation turn count.

Service success indicates successful request
processing and does not independently measure
medical answer accuracy.

---

## 10. Error Handling Architecture

| Condition | System Behavior |
|---|---|
| Empty question | Validation error |
| Invalid input type | Validation error |
| Excessive question length | Validation error |
| Unsafe question | Blocked input response |
| Ambiguous question | Clarification response |
| Missing retrieval context | No-context response |
| Unsafe generated answer | Blocked output response |
| Invalid citations | No-context response |
| Processing exception | Service error response |

The system separates validation failures
from general processing exceptions.

---

## 11. Privacy-Oriented Design

CareMate incorporates privacy-oriented
conversation management through:

- Memory disabled by default.
- Explicit memory consent.
- Per-message memory control.
- Temporary in-memory storage.
- Session isolation.
- Conversation reset functionality.
- Conversation history clearing.

These controls limit the use of conversation
context within the application.

They do not constitute a guarantee that external
AI providers retain no request data.

External model processing is subject to the
applicable provider configuration and policies.

---

## 12. Project Structure

    CareMate/
    ├── app.py
    ├── config.py
    ├── requirements.txt
    ├── requirements-lock.txt
    ├── .env.example
    ├── .gitignore
    ├── .streamlit/
    ├── assets/
    ├── core/
    │   ├── __init__.py
    │   ├── document_loader.py
    │   ├── embeddings.py
    │   ├── guardrails.py
    │   ├── llm.py
    │   ├── memory.py
    │   ├── rag_engine.py
    │   ├── retriever.py
    │   ├── text_splitter.py
    │   ├── topic_detector.py
    │   └── vector_store.py
    ├── services/
    │   ├── __init__.py
    │   ├── chat_service.py
    │   └── document_service.py
    ├── ui/
    │   ├── __init__.py
    │   ├── chat_page.py
    │   ├── knowledge_page.py
    │   ├── about_page.py
    │   ├── sidebar.py
    │   └── theme.py
    ├── data/
    │   ├── knowledge_base/
    │   ├── processed/
    │   └── vector_store/
    ├── scripts/
    ├── tests/
    └── docs/
        ├── architecture.md
        ├── evaluation_results.md
        └── REGRESSION_TEST_REPORT.md

The structure above highlights the principal
application modules and documentation resources.

---

## 13. Architecture Validation

The architecture is supported by functional
and integration testing of its major components.

| Component | Recorded Test Result |
|---|---|
| FAISS Vector Store | 3/3 Passed |
| Semantic Retriever | 5/5 Passed |
| Conversation Memory | 15/15 Passed |
| RAG Memory Integration | 12/12 Passed |
| RAG Engine Integration | 3/3 RAG Queries Passed |
| Chat Service | 18/18 Passed |

Additional RAG Engine checks include response
serialization, empty question validation,
and no-context handling.

Detailed regression testing information is
available in:

[Regression Testing Report](REGRESSION_TEST_REPORT.md)

Passing these tests demonstrates successful
execution of the tested scenarios. It does not
establish universal system reliability or
clinical accuracy.

---

## 14. Architectural Strengths

- Separation of application responsibilities.
- Modular AI processing components.
- Knowledge-based response generation.
- Context-aware semantic retrieval.
- Source citation transparency.
- Multi-stage medical safety validation.
- Consent-based conversation memory.
- Structured response metadata.
- Functional and integration testing.
- Extensible application structure.

---

## 15. System Limitations

- Responses depend on knowledge base coverage.
- Retrieval quality depends on embedding quality
  and similarity-based matching.
- Citation validity does not guarantee factual
  correctness of generated statements.
- External AI generation requires service
  availability and network connectivity.
- Response latency may vary.
- In-memory conversation context is not durable.
- Medical safety guardrails cannot guarantee
  detection of every unsafe response.
- Clinical validation is outside the scope of
  the current software test results.

---

## 16. Future Development

Potential future improvements include:

- Expanded health knowledge coverage.
- More comprehensive retrieval evaluation.
- Claim-level citation verification.
- Automated regression testing.
- Performance and latency optimization.
- Additional medical safety test scenarios.
- Accessibility improvements.
- Multilingual health education support.
- Independent expert review of medical content.

---

## 17. Conclusion

CareMate implements a modular RAG architecture
that combines semantic retrieval, Gemini-based
response generation, medical safety guardrails,
source citations, and consent-based conversation
memory.

The architecture provides a maintainable
foundation for developing a knowledge-based
health education assistant.

CareMate remains an educational information
system and is not intended to replace qualified
healthcare professionals.

---

**Project:** CareMate

**Document:** System Architecture

**Architecture:** Retrieval-Augmented Generation

**Documentation Date:** December 23, 2026


---

## 18. LLM Reliability Architecture

The LLM engine uses Google Gemini SDK HTTP configuration
to limit request timeouts and retry attempts.

### 18.1 Reliability Configuration

- Request timeout: 30000 milliseconds.
- Maximum attempts: 2, including the initial request.
- Initial retry delay: 1 second.
- Maximum retry delay: 3 seconds.
- Exponential base: 2.0.
- Jitter: 0.0.
- Retry HTTP status codes: 408, 429, 500, 502, 503, 504.
- Fallback HTTP status codes additionally include 404.

### 18.2 Fallback Processing Flow

```mermaid
flowchart TD
    A[Validated RAG Prompt] --> B[Primary Gemini Model]
    B --> C{Successful Response?}
    C -->|Yes| G[Output Safety Validation]
    C -->|No| D{Fallback Eligible?}
    D -->|Yes| E[Fallback Gemini Model]
    D -->|No| H[Controlled Error Response]
    E --> F{Successful Response?}
    F -->|Yes| G
    F -->|No| H
    G --> I[Final Response]
```

### 18.3 Reliability Considerations

Retry attempts are bounded for each model request.
The configured request timeout is not a global end-to-end
response deadline.

Total processing time may increase because of retrieval,
retry delays, fallback generation, and network conditions.

The application remains dependent on external Gemini API
availability and quota limitations.

