# LLM Agent API & AI Security Assessment

A security-focused LLM-powered API application built with FastAPI to explore and assess security risks in AI agent architectures.

The project combines API development with practical security testing, focusing on authentication, authorization, cross-user data isolation, and emerging LLM agent security risks.

## Project Objectives

- Build an authenticated LLM-powered API application.
- Understand and test API security vulnerabilities through practical scenarios.
- Identify Broken Object Level Authorization (BOLA) vulnerabilities.
- Implement security fixes and verify them through retesting.
- Assess risks associated with LLM agents, including prompt injection and unauthorized tool execution.

## Technology Stack

- **Backend:** Python, FastAPI
- **Database:** SQLite, SQLAlchemy
- **Authentication:** JWT
- **Password Hashing:** Argon2
- **Validation:** Pydantic
- **HTTP Client:** HTTPX
- **LLM Runtime:** Ollama
- **LLM Model:** Qwen 2.5 (0.5B)
- **Security Testing:** Burp Suite, Swagger UI

## Current Features

- User registration and authentication.
- JWT-based authentication.
- Role-based access control.
- User profile endpoints.
- Conversation creation and listing.
- Conversation ownership enforcement.
- LLM chat endpoint.
- Local LLM integration through Ollama.

## Security Assessment

### Completed Security Tests

| ID | Vulnerability | Initial Result | Remediation |
|---|---|---|---|
| BOLA-01 | Cross-User Profile Access | Vulnerable | Fixed and retested |
| BOLA-02 | Cross-User Conversation Access | Vulnerable | Fixed and retested |

### BOLA-01: Cross-User Profile Access

**Issue:** An authenticated user could access another user's profile by manipulating the user ID.

**Impact:** Unauthorized access to another user's profile information.

**Remediation:** Enforced ownership validation before returning profile information.

**Retest:** Cross-user access was blocked with HTTP 403, while legitimate access remained functional.

**Evidence:** `security/reports/BOLA-01-Cross-User-Profile-Access.png`

### BOLA-02: Cross-User Conversation Access

**Issue:** An authenticated user could retrieve another user's conversation by changing the conversation ID.

**Impact:** Unauthorized disclosure of private conversation data.

**Remediation:** Added an ownership condition to the database query using the authenticated user's ID.

**Retest:** Unauthorized access returned HTTP 404, while access to the user's own conversation remained functional.

**Evidence:** `security/reports/BOLA-02-Cross-User-Conversation-Access.png`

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
│   │   └── security.py
│   ├── database/
│   │   ├── connection.py
│   │   ├── init_db.py
│   │   └── session.py
│   ├── models/
│   │   ├── conversation.py
│   │   ├── message.py
│   │   ├── schemas.py
│   │   └── user.py
│   ├── services/
│   │   └── llm_service.py
│   └── main.py
├── security/
│   └── reports/
│       ├── BOLA-01-Cross-User-Profile-Access.png
│       └── BOLA-02-Cross-User-Conversation-Access.png
├── .gitignore
├── README.md
└── requirements.txt

```



## Setup Instructions

### 1. Clone the Repository

Clone the project and enter its directory:

```bash
git clone https://github.com/ishantchandola/llm-agent-api-security.git
cd llm-agent-api-security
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

Download the required model:

```bash
ollama pull qwen2.5:0.5b
```

Ensure the Ollama service is running.

The application connects to:

`http://127.0.0.1:11434/api/chat`

### 6. Initialize the Database

```bash
python -m app.database.init_db
```

### 7. Start the Application

```bash
uvicorn app.main:app --reload
```

### 8. Access API Documentation

Open the following URL in your browser:

`http://127.0.0.1:8000/docs`

## Planned Security Assessment

- Prompt Injection
- Unauthorized Tool Invocation
- Cross-User Data Leakage through LLM interactions
- Agent Tool Authorization
- Secure handling of sensitive information
- Security controls and remediation validation

## Disclaimer

This project is intended for educational and authorized security testing purposes. All security assessments are performed against the intentionally developed local application environment.
