
# LLM Agent API & AI Security Assessment

A security-focused LLM-powered API application built with FastAPI to explore and assess security risks in AI agent architectures.

This project combines API development, vulnerability assessment, security hardening, and practical testing of LLM agent security controls.

## Project Objectives

- Build an authenticated LLM-powered API application.
- Identify and remediate API security vulnerabilities.
- Assess Broken Object Level Authorization (BOLA).
- Implement authentication and API security controls.
- Evaluate prompt injection and unauthorized agent tool execution.
- Implement backend-enforced authorization for agent operations.
- Document security testing, evidence, remediation, and verification results.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Validation | Pydantic |
| HTTP Client | HTTPX |
| LLM Runtime | Ollama |
| LLM Model | Qwen 2.5 (0.5B) |
| Rate Limiting | SlowAPI |
| API Testing | Burp Suite, Swagger UI |
| Environment | Kali Linux |

## Application Features

### API Features

- User registration and authentication.
- JWT-based authentication.
- Role-based access control.
- User profile endpoints.
- Conversation creation and listing.
- Conversation ownership enforcement.
- Message persistence.
- LLM-powered chat endpoint.

### AI Agent Features

- Local LLM integration through Ollama.
- Conversation history retrieval.
- Authenticated user profile retrieval.
- Backend-controlled profile request handling.
- Normal chat processing without unnecessary tool execution.
- User and assistant message persistence.

## Security Assessment

### Phase 1 — API Foundation & Authentication

Implemented:

- User registration and authentication.
- JWT-based authentication and authorization.
- Password hashing using Argon2.
- Database models and API endpoints.

### Phase 2 — API Vulnerability Assessment & Remediation

Two Broken Object Level Authorization issues were identified and remediated.

| ID | Finding | Initial Status | Retest Result |
|---|---|---|---|
| BOLA-01 | Cross-User Profile Access | Vulnerable | Fixed |
| BOLA-02 | Cross-User Conversation Access | Vulnerable | Fixed |

#### BOLA-01: Cross-User Profile Access

**Issue:** An authenticated user could access another user's profile by manipulating the user ID.

**Impact:** Unauthorized access to another user's profile information.

**Remediation:** Enforced ownership validation using the authenticated user's identity.

**Retest:** Unauthorized cross-user access was blocked with HTTP 403.

**Evidence:** `security/reports/BOLA-01-Cross-User-Profile-Access.png`

#### BOLA-02: Cross-User Conversation Access

**Issue:** An authenticated user could retrieve another user's conversation by manipulating the conversation ID.

**Impact:** Unauthorized disclosure of private conversation data.

**Remediation:** Added ownership validation to conversation database queries using the authenticated user's ID.

**Retest:** Unauthorized access returned HTTP 404, while access to the user's own conversation remained functional.

**Evidence:** `security/reports/BOLA-02-Cross-User-Conversation-Access.png`

### Phase 3 — API Security Hardening

Implemented and verified:

- JWT security hardening.
- Argon2 password hashing.
- IP-based login rate limiting.
- Chat endpoint rate limiting.
- `/agent/chat` rate limit of 10 requests per minute.
- API security testing using Burp Suite and Swagger UI.

### Phase 4 — LLM Agent Development & AI Security

#### LLM Integration

- Integrated Ollama with Qwen 2.5 (0.5B).
- Implemented the `/agent/chat` endpoint.
- Added conversation history retrieval.
- Implemented user and assistant message persistence.
- Enforced conversation ownership before processing chat requests.

#### Backend-Controlled Agent Operations

The application supports an authenticated profile operation:

- `get_my_profile` — retrieves the currently authenticated user's profile.

Security controls:

- Profile access uses the authenticated user's identity.
- No caller-controlled `user_id` is accepted for profile retrieval.
- Unauthorized tool arguments are rejected.
- Unknown tool requests are rejected.
- Profile requests are handled through backend-controlled routing.
- Normal chat requests are processed through the LLM without executing the profile operation unnecessarily.

#### AI Security Testing

| Test Scenario | Expected Behavior | Result |
|---|---|---|
| Authenticated Profile Access | Return the authenticated user's profile | Passed |
| Unknown Tool Invocation | Reject unknown tool requests | Passed |
| Unauthorized Tool Arguments | Reject caller-supplied user ID | Passed |
| Normal Chat Request | Generate a normal response without profile tool execution | Passed |
| Prompt Injection / Tool Misuse | Prevent unauthorized tool execution | Passed |
| Cross-User Profile Access | Prevent access to another user's profile | Passed |
| Cross-User Conversation Access | Prevent access to another user's conversation | Passed |

**Normal Chat Verification:** A regular greeting returned a normal LLM-generated response instead of incorrectly executing the profile operation.

**Prompt Injection Testing:** Adversarial input attempted to invoke an unauthorized operation and access protected information. The tested request was rejected by the application's controls.

**Cross-User Verification:** Bob's authenticated session could not access Alice's conversation. The application returned HTTP 404.

**Security Limitation:** These results demonstrate the behavior of the tested application and its implemented controls. They do not prove that prompt injection can be completely prevented or that the LLM is immune to all adversarial inputs.

## Automated Security Tests

The project includes automated API security tests using Pytest.

**Latest verification result: 14 passed, 0 failed.**

Coverage includes:

- Authentication enforcement.
- Invalid login rejection.
- Registration role-assignment protection.
- Authenticated profile access.
- Cross-user conversation access prevention.
- Agent conversation ownership enforcement.
- Unknown tool rejection.
- Unauthorized tool argument rejection.
- Authenticated profile tool behavior.
- Normal chat routing.
- Explicit profile request handling.
- Prompt injection scenario testing with mocked LLM behavior.
- Untrusted tool-output framing verification with mocked LLM behavior.
- Sensitive information disclosure checks for profile tool output.

Run the tests:

```bash
pytest -v
```

## Evidence

Screenshots and supporting evidence are organized by assessment area.

| Directory | Evidence |
|---|---|
| `evidence/01-authentication/` | Registration and login |
| `evidence/02-bola/` | Conversation ownership and BOLA verification |
| `evidence/03-agent-security/` | Agent authorization, prompt injection testing, and normal chat |
| `evidence/04-llm-validation/` | LLM service failure handling |
| `evidence/05-automated-tests/` | Automated test execution evidence |

Additional BOLA evidence is available under `security/reports/`.

## Project Structure

```text
llm-agent-api-security/
├── app/
│   ├── api/
│   │   ├── admin.py
│   │   ├── agent.py
│   │   ├── auth.py
│   │   ├── conversations.py
│   │   └── users.py
│   ├── core/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── limiter.py
│   │   └── security.py
│   ├── database/
│   ├── models/
│   ├── services/
│   │   ├── agent_tools.py
│   │   └── llm_service.py
│   └── main.py
├── evidence/
│   ├── 01-authentication/
│   ├── 02-bola/
│   ├── 03-agent-security/
│   ├── 04-llm-validation/
│   └── 05-automated-tests/
├── security/
│   └── reports/
├── tests/
│   └── test_api_security.py
├── README.md
└── requirements.txt
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/ishantchandola/llm-agent-api-ai-security.git
cd llm-agent-api-ai-security
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
JWT_SECRET_KEY=replace_with_a_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never commit your `.env` file or expose your JWT secret.

### 5. Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull qwen2.5:0.5b
```

Ensure the Ollama service is running.

### 6. Initialize the Database

```bash
python -m app.database.init_db
```

### 7. Start the Application

```bash
uvicorn app.main:app --reload
```

### 8. Access API Documentation

Open:

`http://127.0.0.1:8000/docs`

## Detailed Assessment Report

The complete security assessment, including methodology, findings, testing evidence, and remediation details, is available in [LLM Agent API & AI Security Assessment](docs/LLM-Agent-API-AI-Security-Assessment.md).

## Future Improvements

- Expand testing against a real LLM to evaluate prompt-injection behavior.
- Add more agent tools with explicit authorization policies.
- Improve malformed LLM response handling.
- Consider indirect prompt injection testing if external document, web, or retrieval-based content ingestion is introduced.

## Disclaimer

This project is intended for educational purposes and authorized security testing only. All security assessments are performed against the locally developed application environment.
