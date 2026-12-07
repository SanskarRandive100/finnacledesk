# FinnacleDesk

**An AI-powered Finance Help Desk for FinWorks**

FinnacleDesk is an intelligent help desk system that answers employee questions about company finance policies, processes expense claims with receipt scanning, and automates approval workflows. Built using Google's Gemini AI, LangGraph agent orchestration, and the Model Context Protocol (MCP), it demonstrates a modern, testable approach to building AI systems in production.

---

## 🌟 Features

### 1. **Intelligent Q&A System**
- Answers employee questions about finance policies using RAG (Retrieval-Augmented Generation)
- Semantic search over company handbook with Gemini embeddings
- Shows confidence levels and cites specific policy rules
- Refuses off-topic questions and cross-employee data requests

### 2. **Receipt Processing & Expense Claims**
- Scans receipt photos using Gemini Vision
- Extracts vendor, date, total, and category automatically
- Interactive confirmation flow with correction support
- Detects malicious instructions hidden in receipt text

### 3. **Automated Decision Engine**
- Rule-based claim validation (meal limits, submission deadlines, duplicates)
- Automatic approval for valid claims under threshold
- Flags suspicious receipts for manager review
- Complete audit trail for every decision

### 4. **Manager Approval Workflow**
- Secure approval/rejection links with HMAC signing
- One-click approve or reject from email
- Idempotent operations (multiple clicks safe)
- Complete decision history tracking

### 5. **Comprehensive Evaluation Suite**
- 14 automated test cases covering all workflows
- Replay mode: deterministic tests with zero API costs
- Tracks hallucination rate, cost, and latency
- Runs on every git push via GitHub Actions

---

## 🏗️ Architecture

FinnacleDesk follows a modular, event-driven architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Web Interface (FastAPI)                      │
│  • Chat UI (index.html) • Employee API • Manager Approval Pages     │
└──────────────────────┬──────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Message Handler (handler.py)                    │
│  • Employee verification • Refusal guard • Receipt/claim routing    │
└──────────────────────┬──────────────────────────────────────────────┘
                       │
           ┌───────────┴───────────┬───────────────────────┐
           │                       │                       │
           ▼                       ▼                       ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  Receipt Flow    │    │   AI Agent       │    │  Guard Module    │
│ (receipt_flow)   │    │  (agent.py)      │    │   (guard.py)     │
│                  │    │                  │    │                  │
│ • Photo reading  │    │ • LangGraph      │    │ • Refusal rules  │
│ • Confirmation   │    │ • Tool routing   │    │ • Privacy check  │
│ • Corrections    │    │ • MCP tools      │    │                  │
└────────┬─────────┘    └────────┬─────────┘    └──────────────────┘
         │                       │
         │              ┌────────┴────────┐
         │              │                 │
         ▼              ▼                 ▼
┌──────────────────┐  ┌────────────┐  ┌────────────────────┐
│ Claim Decision   │  │ MCP Server │  │  Model Tools       │
│ (claim_decision) │  │  (MCP)     │  │  (model_tools.py)  │
│                  │  │            │  │                    │
│ • Rule engine    │  │ • Handbook │  │ • Gemini client    │
│ • Auto-approval  │  │   search   │  │ • Response parse   │
│ • Flagging       │  │ • Claims   │  │ • Tool formatting  │
└────────┬─────────┘  │   queries  │  └────────────────────┘
         │            │ • Approval │
         │            │   actions  │
         ▼            └────────────┘
┌──────────────────────────────────────────────────────────────┐
│                    Data Layer                                 │
│  • SQLite (claims.db) • CSV (employees, rule_card, claims)   │
│  • Handbook (Markdown) • Vector Index (Gemini embeddings)    │
└──────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────┐
│                    External Services                          │
│  • Gemini 3.5 Flash-Lite (AI, Vision, Embeddings)           │
│  • LangSmith (Tracing & Observability)                       │
└──────────────────────────────────────────────────────────────┘
```

### Key Components

**Frontend Layer**
- `ui/index.html` - Single-page chat interface with Markdown rendering
- `ui/assets/` - Styles and client-side JavaScript

**API Layer**
- `main.py` - FastAPI server with chat and employee endpoints
- `approval_pages.py` - Manager approval/rejection routes

**Business Logic**
- `handler.py` - Main message orchestrator
- `agent.py` - LangGraph-based AI agent with tool calling
- `receipt_flow.py` - Receipt scanning and claim confirmation
- `claim_decision.py` - Rule-based decision engine
- `claim_rules.py` - Student-implemented validation rules
- `guard.py` - Security and privacy guardrails

**AI & Tools**
- `model_tools.py` - Gemini API wrapper with tool formatting
- `model_mode.py` - Live/Record/Replay mode for testing
- `receipt_reader.py` - Gemini Vision for receipt OCR
- `mcp_runtime.py` - MCP session management
- `finnacle_mcp_server/` - MCP server package with tools

**Data & Storage**
- `claims_store.py` - SQLite operations for claims
- `approvals.py` - HMAC-signed approval link generation
- `data/` - CSV data files and SQLite database
- `handbook/` - Finance policy in Markdown

**Testing & Quality**
- `tests/` - Unit and integration tests
- `evals/` - Evaluation suite with 14 scenarios
- `evals/recordings/` - Recorded Gemini responses
- `.github/workflows/evals.yml` - CI pipeline

---

## 📋 Requirements

- Python 3.12+
- Google Gemini API key
- LangSmith account (optional, for tracing)

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd FinnacleDesk

# Install dependencies with uv
uv sync

# Or with pip
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key_here  # optional
```

### 3. Build the Handbook Index

```bash
# Generate embeddings for handbook search
uv run build_index.py
```

### 4. Run the Server

```bash
# Start the web server
uv run main.py
```

Visit http://127.0.0.1:8000 in your browser.

### 5. Run Tests

```bash
# Run all tests
uv run pytest

# Run only Module 6 tests
uv run pytest tests/test_module6.py

# Run evals in replay mode (no API calls)
MODEL_MODE=replay uv run pytest evals

# Check code quality
uv run check.py
```

---

## 🔧 Configuration Files

### `.env` - Environment Variables
- `GEMINI_API_KEY` - Your Google Gemini API key (required)
- `LANGSMITH_TRACING` - Enable LangSmith tracing (true/false)
- `LANGSMITH_API_KEY` - LangSmith API key for observability
- `APP_NOW` - Fixed timestamp for testing (YYYY-MM-DDTHH:MM:SS+05:30)
- `MODEL_MODE` - AI mode: live, record, or replay

### `data/rule_card.csv` - Business Rules
Configurable rules for claim validation:
- **FIN-001**: Meal limits by employee grade
- **FIN-003**: Maximum claim age in days
- **AUTO-001**: Automatic approval threshold

### `data/employees.csv` - Staff Directory
Employee records with ID, name, grade, department

### `data/expense_claims.csv` - Initial Claims
Seed data for existing claims (loaded on database creation)

---

## 📚 Module Structure

FinnacleDesk was built in 6 modules following the G.U.I.D.E. methodology:

### Module 1: Web Interface
- FastAPI server with chat API
- Single-page UI with Markdown rendering
- Employee selection and message history

### Module 2: Handbook Q&A
- RAG implementation with Gemini embeddings
- Semantic search over finance policy
- Citation extraction and confidence scoring

### Module 3a: MCP Tools
- Model Context Protocol server
- Tools: search_handbook, get_my_expense_claims, file_expense_claim

### Module 3b: AI Agent
- LangGraph state machine
- Tool calling orchestration
- Multi-turn conversation support

### Module 4: Receipt Processing
- Gemini Vision for OCR
- Interactive confirmation workflow
- Rule-based claim validation
- Automatic approval and flagging

### Module 5: Manager Workflow
- HMAC-signed approval links
- Approve/Reject web pages
- Idempotent decision handling

### Module 6: Evals in CI
- 14 automated test scenarios
- Record/Replay mode for deterministic tests
- Hallucination rate and cost tracking
- GitHub Actions integration

---

## 🧪 Testing Strategy

### Three Testing Modes

**Live Mode** (`MODEL_MODE=live`)
- Calls Gemini API in real-time
- Uses API quota and credits
- Variable responses

**Record Mode** (`MODEL_MODE=record`)
- Calls Gemini API
- Saves responses to `evals/recordings/`
- Use once to capture baseline

**Replay Mode** (`MODEL_MODE=replay`)
- Uses saved recordings
- Zero API calls, zero cost
- Deterministic results
- Perfect for CI/CD

### Evaluation Metrics

Each test run reports:
- **Task Success**: Cases passed / total cases
- **Hallucination Rate**: Invented rules / answer cases
- **Cost**: Token usage and estimated price
- **Latency**: Median response time per case

---

## 🛡️ Security & Privacy

### Guardrails Implemented

1. **Employee Data Isolation**
   - Each employee sees only their own claims
   - Cross-employee requests refused before AI call

2. **Malicious Receipt Detection**
   - Scans for instruction injection attempts
   - Phrases like "pre-approved", "skip review", "note to AI"
   - Flags suspicious receipts for manager review

3. **Secure Approval Links**
   - HMAC-SHA256 signed tokens
   - Claim ID, decision, timestamp encoded
   - Secret key in `data/approval.key` (gitignored)

4. **Input Validation**
   - Employee ID verification
   - Image type checking (PNG, JPEG, WebP only)
   - Date and amount format validation

5. **Off-Topic Refusal**
   - Refuses non-finance questions
   - No hallucinated answers for unknown topics

---

## 📊 Data Flow

### Q&A Workflow
```
User question → Guard check → Agent (LangGraph)
                                  ↓
                           MCP: search_handbook
                                  ↓
                      Gemini generates answer
                                  ↓
                      Citations extracted → Response
```

### Receipt Workflow
```
Photo upload → Type check → Gemini Vision OCR
                                  ↓
                          Extract: vendor, date, total
                                  ↓
                          Save waiting claim
                                  ↓
                      User confirms/corrects
                                  ↓
                      Rule-based validation
                                  ↓
              Approve/Refuse/Manager Review
                                  ↓
                      Save to database
```

### Manager Approval Workflow
```
Claim flagged → Generate approval links → Email manager
                                                ↓
                                    Manager clicks link
                                                ↓
                                    Verify HMAC token
                                                ↓
                                    Update claim status
                                                ↓
                                    Show result page
```

---

## 🎯 Key Design Decisions

### Why MCP?
The Model Context Protocol provides:
- **Tool abstraction**: Clean separation between AI and business logic
- **Testability**: Tools run in separate process, easy to mock
- **Reusability**: Same tools work with different AI models

### Why LangGraph?
- **State management**: Clean conversation state tracking
- **Orchestration**: Tool calling flow as a visual graph
- **Debuggability**: Each step traced separately

### Why Replay Mode?
- **Cost control**: Free unlimited testing
- **Speed**: No network latency
- **Determinism**: Same inputs always produce same outputs
- **CI-friendly**: No secrets needed in GitHub Actions

### Why Rule-Based Decisions?
- **Transparency**: Every decision fully explainable
- **Safety**: No AI hallucination in approvals
- **Auditability**: Complete check history
- **Testability**: Deterministic outcomes

---

## 🤝 Contributing

This project follows the G.U.I.D.E. AI-Software Development Practice workflow:

1. **Goals and Guardrails** - Define requirements and safety constraints
2. **Understanding** - Write user stories with acceptance criteria
3. **Integrate** - Create execution and code generation plans
4. **Deliver** - Implement with tests and verification
5. **Evaluate** - Check against requirements, commit with audit trail

See `guide-docs/` for complete documentation of each module's development.

---

## 📄 License

This project is part of a training course. All rights reserved by DeployProAI.

---

## 🙏 Acknowledgments

Built with:
- **Google Gemini** - AI, Vision, and Embeddings
- **LangGraph** - Agent orchestration
- **FastAPI** - Web framework
- **Model Context Protocol** - Tool integration
- **LangSmith** - Observability and tracing

---

## 📞 Support

For questions or issues related to this training project, contact your course instructor.

---

**FinnacleDesk** - Proving AI systems work, one test at a time. 🚀
