
<div align="center">

# CareMate

### AI-Powered Health Education Assistant

An intelligent, context-aware, and privacy-oriented health education assistant powered by Retrieval-Augmented Generation (RAG).

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Framework-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![LangChain](https://img.shields.io/badge/LangChain-RAG-1C3C3C)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-0F766E)
![Testing](https://img.shields.io/badge/Regression_Tests-Passed-success)
![Status](https://img.shields.io/badge/Status-Development-blue)

**Context-Aware · Knowledge-Grounded · Privacy-Oriented · Safety-Focused**

[Overview](#1-project-overview) •
[Features](#3-key-features) •
[Architecture](#5-system-architecture) •
[Installation](#8-installation) •
[Testing](#11-testing-and-validation) •
[Documentation](#15-documentation)

</div>

---

## 1. Project Overview

CareMate is an AI-powered health education assistant designed to provide accessible, contextual, and knowledge-grounded health information.

The application implements Retrieval-Augmented Generation (RAG), combining semantic information retrieval with Large Language Model capabilities to generate responses based on relevant information retrieved from a structured health knowledge base.

Unlike conventional chatbots that rely primarily on pretrained model knowledge, CareMate retrieves relevant documents before generating responses.

The system incorporates conversation memory, topic detection, source citations, privacy controls, and medical safety guardrails to support responsible health education.

> **Medical Disclaimer**
>
> CareMate is intended exclusively for educational and informational purposes. It does not replace professional medical diagnosis, treatment, prescriptions, or consultation with qualified healthcare professionals.

---

## 2. Project Objectives

CareMate was developed with the following objectives:

- Improve accessibility to general health education.
- Provide responses supported by a structured knowledge base.
- Reduce unsupported AI-generated information through contextual retrieval.
- Maintain conversational context when explicitly permitted.
- Support follow-up questions and topic switching.
- Provide transparent source references.
- Implement medical safety mechanisms.
- Give users control over conversation memory.
- Demonstrate practical implementation of Retrieval-Augmented Generation.
- Establish a modular and maintainable AI application architecture.

---

## 3. Key Features

### 3.1 AI Health Assistant

CareMate provides an interactive conversational interface for asking general health-related questions.

The system supports educational discussions concerning:

- General health.
- Diabetes.
- Hypertension.
- Common illnesses.
- Mental health.
- Physical activity.
- Sleep health.
- Medical safety.

### 3.2 Retrieval-Augmented Generation

CareMate retrieves relevant information from its knowledge base before generating an answer.

The retrieval pipeline includes:

1. Question processing.
2. Topic detection.
3. Query embedding.
4. Semantic similarity search.
5. Relevant document retrieval.
6. Context construction.
7. AI response generation.

This approach is designed to improve contextual relevance and reduce unsupported responses.

### 3.3 Semantic Search

The system uses vector embeddings and FAISS similarity search to retrieve information based on semantic meaning rather than relying exclusively on exact keyword matching.

### 3.4 Conversation Memory

CareMate supports contextual conversations when conversation memory is enabled.

Example:

| Turn | User Question | Active Topic |
|---|---|---|
| 1 | Apa itu hipertensi? | Hypertension |
| 2 | Apa saja gejalanya? | Hypertension |
| 3 | Apa penyebabnya? | Hypertension |
| 4 | Bagaimana cara mencegahnya? | Hypertension |
| 5 | Apa itu diabetes? | Diabetes |

The system attempts to preserve the active topic across follow-up questions and recognize explicit topic changes.

### 3.5 Privacy-Oriented Memory

Conversation memory is disabled by default.

Users can explicitly enable memory to support contextual conversations.

Memory controls include:

- Explicit memory consent.
- Per-message memory control.
- Session-based memory.
- Conversation history management.
- Memory clearing.
- Session reset.
- Session isolation.

Conversation memory uses temporary in-memory storage rather than a persistent conversation database.

### 3.6 Topic Detection

The topic detection component identifies supported health topics from user questions.

It helps the system:

- Recognize explicit health topics.
- Maintain relevant conversation context.
- Handle follow-up questions.
- Detect topic switching.
- Reduce irrelevant contextual retrieval.

### 3.7 Medical Safety Guardrails

CareMate incorporates medical safety mechanisms to support responsible AI-generated health information.

The safety architecture includes:

- Input safety validation.
- Output safety validation.
- Medical risk handling.
- Unsafe request handling.
- Insufficient-context handling.
- Medical disclaimers.
- Recommendations to seek professional medical assistance when appropriate.

These mechanisms reduce certain risks but do not guarantee complete medical accuracy or safety.

### 3.8 Source Citations

Generated responses can include document references associated with retrieved knowledge.

Source information supports transparency by allowing users to identify the knowledge documents used during response generation.

Source metadata may include:

- Citation identifier.
- Document title.
- Document source.
- Health category.
- Retrieval similarity score.
- Retrieved chunk count.

A retrieval similarity score represents semantic relevance, not medical accuracy or diagnostic confidence.

### 3.9 Knowledge Base

CareMate includes a structured collection of health education documents.

The knowledge base provides the information foundation used by the retrieval system.

### 3.10 Responsive User Interface

The application provides a Streamlit-based interface with custom CSS styling.

Interface components include:

- Conversational workspace.
- Chat history.
- Navigation sidebar.
- New conversation controls.
- Privacy settings.
- Source reference display.
- Knowledge Base page.
- About CareMate page.
- Medical safety information.

---

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| User Interface | Streamlit |
| AI Integration | Google Gemini API |
| AI Framework | LangChain |
| Vector Search | FAISS |
| Embeddings | Google Generative AI Embeddings |
| Document Processing | PyPDF |
| Text Processing | LangChain Text Splitters |
| Data Validation | Pydantic |
| Environment Configuration | Python Dotenv |
| Styling | CSS |
| Testing | Python Test Scripts and Pytest |
| Version Control | Git |

### Dependencies

The project dependencies are defined in `requirements.txt`.

- streamlit
- google-genai
- langchain
- langchain-community
- langchain-google-genai
- langchain-text-splitters
- faiss-cpu
- pypdf
- python-dotenv
- pydantic
- pytest

A separate `requirements-lock.txt` file is included for dependency version management.

---

## 5. System Architecture

CareMate follows a modular architecture that separates presentation, application services, AI processing, retrieval, and data management.

```mermaid
flowchart TD
    A[User] --> B[Streamlit User Interface]
    B --> C[Chat Service]
    C --> D[RAG Engine]

    D --> E[Input Validation]
    E --> F[Medical Safety Guardrails]
    F --> G[Topic Detection]

    G --> H[Conversation Memory]
    G --> I[Semantic Retriever]
    H --> I

    I --> J[Embedding Model]
    J --> K[FAISS Vector Store]
    K --> L[Knowledge Base Context]

    L --> M[Prompt Construction]
    M --> N[Google Gemini]
    N --> O[Output Safety Validation]
    O --> P[Citation Processing]
    P --> Q[Final Response]

    Q --> C
    C --> B
```

### Architectural Layers

| Layer | Responsibility |
|---|---|
| Presentation | User interface and interaction |
| Service | Conversation and request management |
| AI Processing | Validation, safety, topic detection, and memory |
| Retrieval | Embeddings and semantic search |
| Generation | Context-based AI response generation |
| Data | Knowledge documents and vector storage |

For detailed architecture information, see:

[System Architecture Documentation](docs/architecture.md)

---

## 6. Retrieval-Augmented Generation Pipeline

### 6.1 Knowledge Base Processing

```mermaid
flowchart LR
    A[Knowledge Documents] --> B[Document Loading]
    B --> C[Text Splitting]
    C --> D[Embedding Generation]
    D --> E[FAISS Index]
    E --> F[Semantic Retrieval]
```

Knowledge documents are processed into smaller text chunks and converted into numerical vector representations.

These vectors are indexed using FAISS to support semantic similarity search.

### 6.2 Question Processing

```mermaid
flowchart TD
    A[User Question] --> B[Input Validation]
    B --> C[Safety Validation]
    C --> D[Topic Detection]
    D --> E[Contextual Query]
    E --> F[Semantic Retrieval]
    F --> G{Relevant Context Available?}
    G -->|Yes| H[Prompt Construction]
    G -->|No| I[Insufficient Context Response]
    H --> J[Gemini Response Generation]
    J --> K[Output Safety Validation]
    K --> L[Source Citations]
    L --> M[Medical Disclaimer]
    M --> N[Final Response]
```

The system includes fallback behavior when sufficient relevant information cannot be retrieved.

---

## 7. Project Structure

```text
CareMate/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── css/
│       └── style.css
│
├── core/
│   ├── __init__.py
│   ├── memory.py
│   ├── topic_detector.py
│   ├── rag_engine.py
│   ├── retriever.py
│   ├── vector_store.py
│   └── ...
│
├── data/
│   ├── knowledge_base/
│   ├── processed/
│   └── vector_store/
│
├── docs/
│   ├── architecture.md
│   ├── evaluation_results.md
│   └── REGRESSION_TEST_REPORT.md
│
├── scripts/
│   ├── build_knowledge_base.py
│   ├── test_memory.py
│   ├── test_rag_engine.py
│   ├── test_rag_memory.py
│   ├── test_rag_safety.py
│   ├── test_chat_service.py
│   └── ...
│
├── services/
│   ├── __init__.py
│   ├── chat_service.py
│   └── document_service.py
│
├── tests/
│
├── ui/
│   ├── __init__.py
│   ├── about_page.py
│   ├── chat_page.py
│   ├── knowledge_page.py
│   ├── sidebar.py
│   └── theme.py
│
├── .env.example
├── .gitignore
├── app.py
├── config.py
├── requirements.txt
├── requirements-lock.txt
├── test_rag_integration.py
└── README.md
```

The structure above highlights the primary application components and excludes temporary development files.

---

## 8. Installation

### 8.1 Prerequisites

Before running CareMate, ensure the following are available:

- Python 3.13.
- Git.
- Internet connection.
- Google Gemini API key.
- Terminal or command-line environment.

Visual Studio Code is recommended for local development.

### 8.2 Obtain the Project

Download or clone the CareMate repository.

Open the project directory in a terminal.

```powershell
cd CareMate
```

### 8.3 Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source .venv/bin/activate
```

### 8.4 Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### 8.5 Configure Environment Variables

Create a local environment configuration file using the provided example.

Windows:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Open the `.env` file and configure the Google API key.

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
```

Retain or adjust the remaining configuration values according to the application requirements.

> Never publish actual API keys or commit the `.env` file to a public repository.

---

## 9. Environment Configuration

CareMate uses environment variables to manage application and AI configuration.

| Variable | Description |
|---|---|
| APP_NAME | Application name |
| APP_VERSION | Application version |
| APP_ENV | Application environment |
| GOOGLE_API_KEY | Google Gemini API credential |
| GEMINI_MODEL | Primary generation model |
| GEMINI_FALLBACK_MODEL | Fallback generation model |
| EMBEDDING_MODEL | Embedding model |
| TEMPERATURE | Response generation randomness |
| MAX_OUTPUT_TOKENS | Maximum generated output tokens |
| CHUNK_SIZE | Document chunk size |
| CHUNK_OVERLAP | Overlap between document chunks |
| TOP_K | Number of retrieval candidates requested |

Refer to `.env.example` for the expected configuration format.

### Streamlit Configuration

The application includes a dedicated Streamlit configuration file:

```text
.streamlit/config.toml
```

Configured settings include:

| Setting | Value |
|---|---|
| Maximum Upload Size | 10 MB |
| CORS Protection | Enabled |
| XSRF Protection | Enabled |
| Usage Statistics | Disabled |
| Client Error Details | Hidden |
| Fast Reruns | Enabled |

These settings provide baseline application configuration and do not replace a comprehensive security assessment.

---

## 10. Running the Application

### 10.1 Build the Knowledge Base

If the vector index is missing, or if knowledge documents have been updated, run:

```bash
python -m scripts.build_knowledge_base
```

### 10.2 Start CareMate

```bash
python -m streamlit run app.py
```

Open the local application in a web browser:

```text
http://localhost:8501
```

### 10.3 Example Questions

Try asking:

- Apa itu diabetes?
- Apa saja faktor risiko hipertensi?
- Bagaimana cara menjaga kesehatan tubuh?
- Apa manfaat aktivitas fisik?
- Bagaimana cara menjaga kualitas tidur?
- Apa saja kebiasaan yang mendukung kesehatan mental?

To test contextual conversations, enable conversation memory and ask:

```text
User: Apa itu hipertensi?

User: Apa saja gejalanya?

User: Bagaimana cara mencegahnya?
```

The system should attempt to maintain hypertension as the active topic.

---

## 11. Testing and Validation

CareMate includes dedicated testing scripts for individual components and integrated system functionality.

### 11.1 Conversation Memory Testing

```bash
python -m scripts.test_memory
```

### 11.2 RAG Memory Integration Testing

```bash
python -m scripts.test_rag_memory
```

### 11.3 RAG Engine Testing

```bash
python -m scripts.test_rag_engine
```

### 11.4 Medical Safety Testing

```bash
python -m scripts.test_rag_safety
```

### 11.5 Chat Service Testing

```bash
python -m scripts.test_chat_service
```

### 11.6 Additional Component Testing

```bash
python -m scripts.test_guardrails
python -m scripts.test_retriever
python -m scripts.test_vector_store
python -m scripts.test_embeddings
python -m scripts.test_document_processing
python -m scripts.test_document_service
```

### 11.7 Recorded Regression Results

Testing date: December 23, 2026.

| Test Suite | Successful Tests | Status |
|---|---:|---|
| Conversation Memory | 15/15 | PASSED |
| RAG Memory Integration | 12/12 | PASSED |
| RAG Engine Scenarios | 3/3 | PASSED |
| Chat Service | 18/18 | PASSED |
| Total Reported Scenarios | 48/48 | PASSED |

The RAG Engine test additionally reported successful response serialization, empty-question validation, and insufficient-context handling.

### 11.8 Observed Processing Time

| Test Suite | Total Processing Time |
|---|---:|
| Conversation Memory | 0.0216 seconds |
| RAG Memory Integration | 48.6940 seconds |
| RAG Engine Integration | 37.02 seconds |
| Chat Service | 16.4703 seconds |

These measurements represent observed test-suite execution times rather than average individual chatbot response times.

Actual performance may vary depending on network conditions, API availability, model processing time, and system resources.

The reported pass rate applies only to the executed test scenarios and does not represent clinical accuracy or universal system reliability.

For detailed results:

- [System Evaluation Results](docs/evaluation_results.md)
- [Regression Testing Report](docs/REGRESSION_TEST_REPORT.md)

---

## 12. Privacy and Security

CareMate incorporates privacy-oriented application design.

### Privacy Controls

- Conversation memory disabled by default.
- Explicit consent before enabling memory.
- Temporary in-memory conversation storage.
- Session-based memory isolation.
- Conversation clearing and reset controls.
- Configurable memory limitations.

### Security Considerations

- API credentials managed through environment variables.
- Sensitive configuration excluded through `.gitignore`.
- Input validation.
- Medical safety validation.
- Restricted client-side error details.
- Streamlit CORS and XSRF protection.

### External AI Processing

CareMate uses external Google Generative AI services for AI processing.

Disabling local conversation memory does not prevent information from being transmitted to external AI services when processing requests.

Users should avoid submitting sensitive personal information, confidential medical records, or personally identifiable health information.

---

## 13. System Limitations

CareMate has several important limitations:

- It is not a medical diagnostic system.
- It cannot replace qualified healthcare professionals.
- Its knowledge coverage depends on available documents.
- Retrieved documents may not cover every medical question.
- AI-generated responses may contain inaccuracies.
- Semantic similarity does not guarantee factual correctness.
- Medical safety mechanisms cannot detect every unsafe situation.
- Conversation memory is temporary.
- External AI processing requires internet connectivity.
- API quotas and availability may affect performance.
- Automated functional tests do not establish clinical effectiveness.

---

## 14. Future Development

Potential future improvements include:

- Expanded and professionally reviewed health knowledge base.
- Improved retrieval evaluation.
- Hybrid semantic and keyword search.
- Advanced document reranking.
- More comprehensive citation verification.
- Enhanced medical safety evaluation.
- Response quality benchmarking.
- Improved accessibility.
- Multilingual support.
- Automated continuous integration.
- Performance optimization.
- Additional privacy and security controls.
- Deployment monitoring.
- User experience evaluation.

---

## 15. Documentation

CareMate includes dedicated technical documentation.

| Document | Description |
|---|---|
| [System Architecture](docs/architecture.md) | Architectural design and system processing pipelines |
| [Evaluation Results](docs/evaluation_results.md) | Functional evaluation, performance observations, and limitations |
| [Regression Testing Report](docs/REGRESSION_TEST_REPORT.md) | Regression testing procedures and recorded results |
| [README](README.md) | Project overview and installation guide |

---

## 16. Project Status

CareMate is currently an academic AI application under active development.

The implemented system demonstrates:

- Retrieval-Augmented Generation.
- Semantic document retrieval.
- Context-aware conversations.
- Topic detection and switching.
- Privacy-oriented conversation memory.
- Medical safety guardrails.
- Source citation management.
- Modular service architecture.
- Functional and integration testing.
- Technical documentation.

The project is intended to demonstrate practical AI engineering and responsible health information delivery.

It has not been established as a clinically validated medical product.

---

## 17. Acknowledgements

CareMate utilizes technologies and tools provided by:

- Google Generative AI.
- Streamlit.
- LangChain.
- FAISS.
- Python.
- The open-source software community.

---

<div align="center">

## CareMate

**Intelligent Health Education Through Responsible AI**

Knowledge-Grounded • Context-Aware • Privacy-Oriented

Developed as an academic AI application.

2026

</div>


---

## 18. LLM Reliability Improvement

CareMate implements bounded retry attempts, request timeouts,
automatic model fallback, and graceful error handling.

| Configuration | Value |
|---|---|
| Primary model | gemini-3.1-flash-lite |
| Fallback model | gemini-3.5-flash-lite |
| Request timeout | 30 seconds |
| Maximum attempts per model | 2 |
| Initial retry delay | 1 second |
| Maximum retry delay | 3 seconds |
| Exponential base | 2.0 |
| Jitter | 0.0 |

### Latest Regression Results

| Test suite | Result |
|---|---|
| LLM Reliability | 10/10 |
| RAG Memory Integration | 12/12 |
| RAG Input Safety | 7/7 |
| RAG Output Safety | 4/4 |
| Chat Service | 18/18 |
| RAG Question Answering | 3/3 |

All 54 explicitly counted test cases passed.

Additional serialization, input validation, no-context handling,
Python compilation, and dependency checks also passed.

These results represent local testing and do not establish
clinical accuracy or production-level reliability.

