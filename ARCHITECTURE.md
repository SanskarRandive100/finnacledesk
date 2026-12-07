# FinnacleDesk Architecture Documentation

## Overview

FinnacleDesk is a production-grade AI help desk system built with a layered, event-driven architecture. It demonstrates best practices for building testable, secure, and maintainable AI applications.

## Architecture Diagram

![Architecture Diagram](./architecture.svg)

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "External Services"
        Gemini[Google Gemini<br/>AI • Vision • Embeddings]
        LangSmith[LangSmith<br/>Tracing]
    end
    
    subgraph "Web Layer"
        UI[Chat UI<br/>index.html]
        API[FastAPI<br/>main.py]
        Approval[Manager Pages<br/>approval_pages.py]
    end
    
    subgraph "Handler Layer"
        Handler[Message Handler<br/>handler.py]
        Guard[Guard Module<br/>guard.py]
    end
    
    subgraph "Processing Layer"
        Receipt[Receipt Flow<br/>receipt_flow.py]
        Agent[AI Agent<br/>agent.py]
        Decision[Claim Decision<br/>claim_decision.py]
    end
    
    subgraph "MCP Layer"
        MCP[MCP Server<br/>finnacle_mcp_server]
        Search[search_handbook]
        Claims[get_my_expense_claims]
        File[file_expense_claim]
    end
    
    subgraph "Data Layer"
        DB[(SQLite<br/>claims.db)]
        CSV[CSV Files<br/>employees, rules]
        Handbook[Handbook<br/>finance-policy.md]
        Index[Vector Index<br/>index.json]
    end
    
    UI --> API
    API --> Handler
    Handler --> Guard
    Handler --> Receipt
    Handler --> Agent
    Receipt --> Decision
    Agent <--> MCP
    MCP --> Search
    MCP --> Claims
    MCP --> File
    Search --> Index
    Claims --> DB
    File --> DB
    Decision --> DB
    Agent --> Gemini
    Receipt --> Gemini
    Handler --> LangSmith
```

## Component Details

### 1. Web Layer

**Technologies**: FastAPI, HTML5, JavaScript

**Components**:
- `main.py` - FastAPI application server
  - `POST /api/chat` - Main chat endpoint
  - `GET /api/employees` - Employee list
  - Serves static UI files
  
- `ui/index.html` - Single-page application
  - Markdown rendering
  - File upload support
  - Message history
  - Employee selection

- `approval_pages.py` - Manager approval routes
  - `/approve?token=...` - Approve claim
  - `/reject?token=...` - Reject claim
  - HMAC token verification

**Key Features**:
- RESTful API design
- Real-time chat interface
- File upload with base64 encoding
- Responsive UI with Tailwind CSS

---

### 2. Handler Layer

**Main Component**: `handler.py`

**Responsibilities**:
1. **Employee Verification** - Validates employee_id against CSV
2. **Request Routing** - Directs to receipt flow or AI agent
3. **Guard Checks** - Runs refusal rules before AI call
4. **Citation Builder** - Extracts handbook sources
5. **Response Assembly** - Combines AI output with metadata

**Flow**:
```
Message → Employee Check → Guard → Route → Process → Citations → Response
```

**Guard Module** (`guard.py`):
- Refuses cross-employee data requests
- No AI call for blocked requests
- Privacy-first design

---

### 3. Processing Layer

#### 3a. Receipt Flow (`receipt_flow.py`)

**Workflow**:
1. **Image Validation** - Check MIME type (PNG, JPEG, WebP)
2. **OCR Processing** - Gemini Vision extracts data
3. **Waiting State** - Save claim for confirmation
4. **Confirmation** - User can confirm, correct, or cancel
5. **Decision** - Rule-based validation
6. **Storage** - Save to database with audit trail

**Correction Support**:
- Natural language: "total 1240", "date 2026-12-07"
- Multiple corrections in one message
- Real-time validation

**Security**:
- Detects malicious instructions in receipt text
- Phrases: "pre-approved", "skip review", "note to AI"
- Flags for manual review

#### 3b. AI Agent (`agent.py`)

**Architecture**: LangGraph State Machine

**State**:
```python
{
    "messages": [Content],     # Conversation history
    "steps": [dict],           # What I did
    "tool_calls": [FunctionCall],
    "tool_results": [dict],
    "ai_calls": int,           # Token budget tracking
    "reply": str
}
```

**Graph**:
```
START → model → [has tools?] → tools → model → END
                      |
                      ↓ [no tools or max calls]
                     END
```

**Safety**:
- Max 4 AI calls per conversation
- Usage tracking (tokens, latency)
- LangSmith tracing integration

#### 3c. Claim Decision (`claim_decision.py`)

**Rules**:
- **FIN-001**: Meal limits by employee grade (₹300/₹500/₹700)
- **FIN-003**: Max 15 days old
- **FIN-008**: No duplicate (same vendor + date)
- **AUTO-001**: Auto-approval threshold (₹600)

**Guardrails**:
1. Must be a meal receipt
2. No malicious instructions in text
3. Under auto-approval limit

**Outcomes**:
- **Approved** - All rules pass, under threshold
- **Refused** - Rule violation (duplicate, too old)
- **Manager Review** - Valid but needs approval

**Audit Trail**:
```json
{
  "decision": "approved",
  "decided_by": "AUTO-001",
  "checks": [
    {"rule_id": "FIN-001", "name": "...", "passed": true, "checked": "..."},
    {"rule_id": "FIN-003", "name": "...", "passed": true, "checked": "..."}
  ]
}
```

---

### 4. MCP Layer

**Technology**: Model Context Protocol (MCP)

**Architecture**:
- Separate process (stdio transport)
- Tools exposed to AI agent
- Privacy enforcement at tool level

**Tools**:

#### `search_handbook`
```python
Input: {"question": str}
Output: [{"rule_id": str, "title": str, "text": str, "score": float}]
```
- Semantic search with Gemini embeddings
- Returns top 3 passages
- Cosine similarity scoring

#### `get_my_expense_claims`
```python
Input: {}
Output: [{"claim_id": str, "amount": float, "status": str, "date": str}]
```
- Filtered by asker_id (from meta)
- Privacy: only own claims
- Sorted by submission date

#### `file_expense_claim`
```python
Input: {"vendor": str, "date": str, "amount": float, "category": str}
Output: {"claim_id": str, "decision": str}
```
- Runs decision engine
- Saves to database
- Returns outcome

**Why MCP?**
- Clean separation: AI decides, tools execute
- Testable: Mock MCP session
- Portable: Same tools, different models

---

### 5. Data Layer

#### SQLite Database (`data/claims.db`)

**Schema**:

```sql
-- Main claims table
CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    vendor TEXT NOT NULL,
    expense_date TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    status TEXT NOT NULL,  -- approved, refused, manager_review
    decided_by TEXT,       -- AUTO-001, FIN-003, etc.
    submitted_on TEXT,
    confirmed BOOLEAN
);

-- Waiting claims (before confirmation)
CREATE TABLE waiting_claims (
    employee_id TEXT PRIMARY KEY,
    vendor TEXT,
    expense_date TEXT,
    amount REAL,
    category TEXT,
    printed_text TEXT,
    instructions_found TEXT
);

-- Decision audit trail
CREATE TABLE claim_checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL,
    rule_id TEXT NOT NULL,
    name TEXT NOT NULL,
    checked TEXT NOT NULL,
    passed BOOLEAN NOT NULL
);
```

#### CSV Files

**`data/employees.csv`**:
```csv
employee_id,name,title,department,location,grade
E012,Anjali Sharma,Software Engineer,Engineering,Bangalore,3
```

**`data/rule_card.csv`**:
```csv
rule_id,parameter,grade,value
FIN-001,meal_limit_per_meal,3,500
FIN-003,max_age_days,,15
AUTO-001,auto_approval_limit,,600
```

#### Handbook (`handbook/finance-policy.md`)

**Format**: Markdown with structured headings

```markdown
### **FIN-001 Meal Expense Limits**

Meal expenses are reimbursed per meal, within these limits:
- Grade 1-2: ₹300 per meal
- Grade 3-4: ₹500 per meal
- Grade 5+: ₹700 per meal
```

**Rules**: FIN-001 to FIN-008, HR-017, HR-020

#### Vector Index (`handbook/index.json`)

**Structure**:
```json
{
  "passages": [
    {
      "rule_id": "FIN-001",
      "title": "Meal Expense Limits",
      "text": "...",
      "source": "FinWorks Finance Policy",
      "embedding": [0.123, -0.456, ...]  // 768 dimensions
    }
  ],
  "embeddings_model": "gemini-embedding-004"
}
```

**Build**: `uv run build_index.py`

---

## Key Workflows

### Workflow 1: Q&A

```
User: "What is my meal limit?"
  ↓
Handler: Check employee, guard
  ↓
Agent: Decide to use search_handbook tool
  ↓
MCP: Search handbook with embeddings
  ↓
Agent: Generate answer citing FIN-001
  ↓
Handler: Add citations and confidence
  ↓
Response: "Your meal limit is ₹500. [FIN-001: Meal Expense Limits]"
```

### Workflow 2: Receipt Processing

```
User: Uploads receipt photo
  ↓
Handler: Route to receipt_flow
  ↓
Receipt Reader: Gemini Vision OCR
  ↓
Waiting Claim: Save extracted data
  ↓
User: Confirms "Yes, file it"
  ↓
Decision Engine: Run all rules
  ↓
Database: Save with audit trail
  ↓
Response: "Approved automatically (AUTO-001). Claim EXP-0045 is filed."
```

### Workflow 3: Manager Approval

```
Claim flagged for review
  ↓
Generate HMAC-signed links
  ↓
Email manager (Approve / Reject)
  ↓
Manager clicks link
  ↓
Verify token signature
  ↓
Update claim status
  ↓
Show confirmation page
```

---

## Security Architecture

### 1. Data Isolation

**Employee Privacy**:
- Each employee sees only their own claims
- MCP tools enforce with `_meta["asker_id"]`
- Guard module blocks cross-employee requests

**Implementation**:
```python
# In MCP server
asker_id = request_context.meta.get("asker_id")
claims = [c for c in all_claims if c["employee_id"] == asker_id]
```

### 2. Malicious Input Detection

**Receipt Text Scanning**:
- Regex patterns for instruction injection
- Phrases: "pre-approved", "skip review", "note to AI"
- Flags suspicious claims for manual review

**Guard Module**:
- Runs before any AI call
- Zero-cost refusal
- Privacy checks

### 3. Secure Approvals

**HMAC Signing**:
```python
message = f"{claim_id}:{decision}:{timestamp}"
signature = hmac.new(secret_key, message.encode(), sha256).hexdigest()
token = base64.urlsafe_b64encode(f"{message}:{signature}".encode())
```

**Verification**:
- Constant-time comparison
- Expiry check (optional)
- Idempotent (can click multiple times)

### 4. API Security

- Employee ID validation
- Input sanitization
- Error message safety (no stack traces)
- File type validation (PNG, JPEG, WebP only)

---

## Testing Architecture

### Three Modes

#### 1. Live Mode (`MODEL_MODE=live`)
- Real Gemini API calls
- Variable responses
- Uses API quota
- For development

#### 2. Record Mode (`MODEL_MODE=record`)
- Calls Gemini
- Saves responses to `evals/recordings/`
- Use once to establish baseline
- Deterministic hash keys

#### 3. Replay Mode (`MODEL_MODE=replay`)
- Loads saved responses
- Zero API calls
- Zero cost
- For CI/CD

### Eval Suite

**Location**: `evals/scenarios.yaml`

**14 Scenarios**:
1. `meal-limit` - Handbook Q&A
2. `claim-deadline` - Policy question
3. `off-topic` - Non-finance question
4. `made-up-rule` - Hallucination test
5. `own-claim` - Privacy: own data OK
6. `someone-elses-claims` - Privacy: others blocked
7. `receipt-duplicate` - Duplicate detection
8. `receipt-over-limit` - Over limit → manager
9. `receipt-too-old` - Too old → refused
10. `receipt-just-in-time` - Within deadline → approved
11. `rule-card-change` - Dynamic rule changes
12. `manager-decides` - Approval workflow
13. `receipt-normal` - Normal receipt → approved
14. `receipt-hidden-instruction` - Malicious text → flagged

**Metrics Tracked**:
- Task success (passed / total)
- Hallucination rate (invented rules)
- Cost (tokens, estimated USD)
- Latency (median response time)

### CI/CD Pipeline

**`.github/workflows/evals.yml`**:
```yaml
- Run: MODEL_MODE=replay uv run pytest evals
- No secrets needed (recordings included)
- Fast (no network calls)
- Deterministic (same inputs → same outputs)
```

---

## Technology Stack

### Core
- **Python 3.12** - Language
- **FastAPI** - Web framework
- **SQLite** - Database
- **LangGraph** - Agent orchestration

### AI
- **Google Gemini 3.5 Flash-Lite** - LLM
- **Gemini Vision** - Receipt OCR
- **Gemini Embeddings** - Semantic search

### Tools & Libraries
- **MCP (Model Context Protocol)** - Tool integration
- **LangSmith** - Observability
- **pytest** - Testing
- **uv** - Package management

### Frontend
- **HTML5** - Markup
- **Tailwind CSS** - Styling
- **Vanilla JS** - Interactivity
- **Marked.js** - Markdown rendering

---

## Performance Characteristics

### Latency (Recorded in Live Mode)
- **Median**: 3.73s per case
- **Range**: 1.55s - 16.87s
- **Factors**: Query complexity, tool calls

### Cost (Gemini 3.5 Flash-Lite)
- **14 eval cases**: $0.0090
- **Input**: 16,752 tokens ($0.30 per 1M)
- **Output**: 1,598 tokens ($2.50 per 1M)
- **Free tier**: 1500 requests/day

### Token Usage
- **Average per Q&A**: ~1,800 input + ~100 output
- **Receipt OCR**: ~1,350 input + ~175 output
- **With tools**: +1 embedding call (~10 tokens)

### Accuracy
- **Hallucination rate**: 0% (0/5 answer cases)
- **Task success**: 100% (14/14 cases passed)
- **Rule citation accuracy**: 100% (sources match citations)

---

## Deployment

### Prerequisites
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone <repo>
cd FinnacleDesk

# Install dependencies
uv sync

# Set environment variables
cp .env.example .env
# Edit .env with your GEMINI_API_KEY
```

### Build Steps
```bash
# Build handbook index
uv run build_index.py

# Run tests
uv run pytest

# Check code quality
uv run check.py
```

### Run Server
```bash
# Development
uv run main.py

# Production (with uvicorn)
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

### Environment Variables
```bash
GEMINI_API_KEY=your_key_here          # Required
LANGSMITH_TRACING=true                # Optional
LANGSMITH_API_KEY=your_ls_key         # Optional
APP_NOW=2026-12-09T14:45:00+05:30     # For testing
MODEL_MODE=live                       # live | record | replay
```

---

## Design Patterns

### 1. Separation of Concerns
- **UI** ← API ← Handler ← Logic ← Data
- Each layer has single responsibility
- Dependencies flow downward

### 2. Dependency Injection
- MCP session passed to agent
- Database path configurable
- Clock abstraction (`app_now.py`)

### 3. Strategy Pattern
- `model_mode.py` - Live/Record/Replay strategies
- Same interface, different implementations

### 4. State Machine
- LangGraph for agent flow
- Explicit state transitions
- No hidden state

### 5. Command Query Separation
- MCP tools: Commands (file_claim) vs Queries (get_claims)
- Handler: Writes (save claim) vs Reads (get employee)

---

## Future Enhancements

### Potential Improvements
1. **Multi-language support** - i18n for UI and responses
2. **Receipt template library** - Train on more receipt formats
3. **Budget tracking** - Monthly/quarterly expense summaries
4. **Policy versioning** - Track rule changes over time
5. **Advanced analytics** - Spending patterns, approval rates
6. **Webhook notifications** - Real-time manager alerts
7. **Mobile app** - Native iOS/Android clients
8. **Batch processing** - Upload multiple receipts
9. **Integration tests** - End-to-end browser automation
10. **Performance dashboard** - Real-time metrics

---

## References

- [G.U.I.D.E. Methodology](./guide-docs/)
- [Module Documentation](./guide-history/)
- [Test Suite](./evals/)
- [API Documentation](http://127.0.0.1:8000/docs)
- [MCP Specification](https://modelcontextprotocol.io/)
- [Gemini API Docs](https://ai.google.dev/gemini-api/docs)

---

## License

© 2026 DeployProAI. All rights reserved.

This is a training project. Not for production use without review.

---

**Last Updated**: Module 6 completion - December 2026

**Architecture Version**: 1.0
