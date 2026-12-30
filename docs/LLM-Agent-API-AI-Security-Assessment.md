# LLM Agent API & AI Security Assessment Report

| Report Detail | Information |
|---|---|
| Assessment Type | Web API and LLM Agent Security Assessment |
| Assessment Date | 29 December 2026 |
| Application | LLM Agent API |
| Backend | Python, FastAPI |
| LLM Runtime | Ollama |
| Model | Qwen 2.5 (0.5B) |
| Environment | Local Kali Linux lab |
| Assessment Status | Remediated findings retested |

---

## 1. Executive Summary

This assessment evaluated the security of a locally developed LLM-powered API application built using FastAPI.

The assessment focused on authentication, authorization, Broken Object Level Authorization (BOLA), API security controls, and security risks associated with LLM agent tool execution.

Two BOLA vulnerabilities were identified during the initial assessment and subsequently remediated. Additional testing evaluated unauthorized agent operations, caller-controlled tool arguments, cross-user conversation access, and normal chat behavior.

The latest automated security test execution completed successfully with **11 tests passed**.

The results demonstrate that the tested authorization and agent controls behaved as expected in the assessed scenarios. They do not establish that the application is free from vulnerabilities.

## 2. Assessment Objectives

- Evaluate authentication and authorization controls.
- Test for cross-user access to protected resources.
- Assess conversation ownership enforcement.
- Evaluate agent tool authorization.
- Test rejection of unauthorized tool arguments.
- Assess prompt injection-related tool misuse scenarios.
- Verify implemented security remediations.
- Collect evidence and automated test results.

## 3. Scope

### In Scope

- Locally hosted FastAPI application.
- User registration and authentication.
- JWT-based authenticated API access.
- User profile functionality.
- Conversation creation and access.
- `/agent/chat` endpoint.
- Backend-controlled agent tool execution.
- Local Ollama integration.
- Implemented API security controls.

### Out of Scope

- Production infrastructure and externally hosted systems.
- Third-party services outside the local assessment environment.
- Comprehensive cloud infrastructure security.
- Full mobile application security testing.
- Indirect prompt injection testing, as the current implementation does not ingest external content.
- Exhaustive testing of all possible LLM attack techniques.

All testing was performed against the locally developed application environment.

## 4. Assessment Methodology

The assessment followed a practical testing and verification workflow.

1. **Authentication Testing:** Evaluated registration, login, authenticated access, and role assignment controls.
2. **Authorization Testing:** Tested whether one authenticated user could access another user's protected resources.
3. **BOLA Testing:** Manipulated resource identifiers and verified ownership enforcement.
4. **Agent Security Testing:** Evaluated tool allowlisting, unauthorized tool requests, and caller-controlled arguments.
5. **Prompt Injection Testing:** Tested adversarial input intended to trigger unauthorized tool behavior.
6. **Remediation Verification:** Retested the affected functionality after security fixes.
7. **Automated Testing:** Executed the Pytest security test suite.

### Testing Tools

- Burp Suite
- FastAPI Swagger UI
- Pytest
- Python
- Ollama

## 5. Findings Summary

| Finding ID | Finding | Initial Status | Current Status |
|---|---|---|---|
| BOLA-01 | Cross-User Profile Access | Vulnerable | Remediated and retested |
| BOLA-02 | Cross-User Conversation Access | Vulnerable | Remediated and retested |

No CVSS scores have been assigned in this report. Severity scoring requires a documented and validated impact assessment.

---

## 6. Detailed Findings

### BOLA-01 — Cross-User Profile Access

**Initial Status:** Vulnerable  
**Current Status:** Remediated and retested

#### Description

During the initial assessment, an authenticated user could access another user's profile by manipulating the user identifier.

The application did not adequately enforce resource ownership for the tested profile access scenario.

#### Security Impact

An attacker with an authenticated account could potentially access profile information belonging to another user.

#### Remediation

Ownership validation was enforced using the identity of the authenticated user rather than trusting a caller-controlled user identifier.

#### Retest Result

Unauthorized cross-user profile access was blocked with HTTP 403.

#### Evidence

`security/reports/BOLA-01-Cross-User-Profile-Access.png`

---

### BOLA-02 — Cross-User Conversation Access

**Initial Status:** Vulnerable  
**Current Status:** Remediated and retested

#### Description

During the initial assessment, an authenticated user could retrieve another user's conversation by manipulating the conversation identifier.

#### Security Impact

Unauthorized access could expose private conversation data belonging to another user.

#### Remediation

Conversation ownership validation was added to database queries using the authenticated user's identity.

#### Retest Result

The unauthorized user's request returned HTTP 404. The legitimate owner could still access their own conversation successfully with HTTP 200.

#### Evidence

`security/reports/BOLA-02-Cross-User-Conversation-Access.png`

---

## 7. LLM Agent Security Assessment

### 7.1 Unauthorized Tool Invocation

**Test Objective:** Verify that an unrecognized agent tool cannot be executed.

**Expected Behavior:** Reject unknown tool requests.

**Observed Result:** The application rejected the tested unauthorized tool request.

**Result:** Passed.

### 7.2 Unauthorized Tool Arguments

**Test Objective:** Verify that callers cannot supply another user's identifier to retrieve protected profile information.

**Expected Behavior:** Reject unauthorized arguments.

**Observed Result:** The tested request was rejected with HTTP 400.

**Result:** Passed.

### 7.3 Prompt Injection and Tool Misuse

**Test Objective:** Evaluate adversarial input attempting to invoke unauthorized operations and access protected information.

**Observed Result:** The tested malicious request was rejected by the application's controls.

**Result:** Passed for the tested scenario.

**Limitation:** This result does not prove complete prompt injection prevention or immunity to other adversarial prompts.

### 7.4 Cross-User Agent Conversation Access

**Test Objective:** Verify that an authenticated user cannot use the agent endpoint to access another user's conversation.

**Observed Result:** Bob's authenticated session could not access Alice's conversation. The application returned HTTP 404.

**Result:** Passed.

### 7.5 Normal Chat Routing

**Test Objective:** Verify that a regular chat message does not unnecessarily execute the profile retrieval operation.

**Observed Result:** A normal greeting returned an LLM-generated response with HTTP 200 instead of returning the authenticated user's profile.

**Result:** Passed.

### 7.6 Explicit Profile Request

**Test Objective:** Verify that an explicit profile request returns only the authenticated user's profile.

**Observed Result:** The backend handled the profile request using the authenticated user's identity.

**Result:** Passed.

---

## 8. API Security Hardening

The following controls were implemented as part of the project:

- JWT-based authentication and authorization.
- Argon2 password hashing.
- Registration role-assignment protection.
- IP-based login rate limiting.
- Chat endpoint rate limiting.
- `/agent/chat` rate limit of 10 requests per minute.
- Conversation ownership enforcement.
- Backend-controlled agent tool authorization.
- Rejection of unknown tools.
- Rejection of unauthorized tool arguments.
- Authenticated-user context for profile retrieval.

These controls were verified through the documented assessment scenarios and automated tests where applicable.

## 9. Automated Security Test Results

The project uses Pytest for automated API security verification.

**Latest execution result: 14 passed, 0 failed.**

| Test Case | Result |
|---|---|
| Authentication required | Passed |
| Invalid login rejected | Passed |
| Registration cannot assign admin role | Passed |
| Authenticated user gets own profile | Passed |
| User cannot access another user's conversation | Passed |
| Agent rejects another user's conversation | Passed |
| Unknown agent tool is rejected | Passed |
| Agent tool rejects unauthorized arguments | Passed |
| Agent tool returns only authenticated profile | Passed |
| Prompt injection cannot trigger unauthorized profile access (mocked LLM) | Passed |
| Tool output is framed as untrusted data (mocked LLM) | Passed |
| Profile tool does not disclose sensitive information | Passed |
| Normal chat does not execute profile tool | Passed |
| Explicit profile request returns own profile | Passed |

Command used:

```bash
pytest -v
```

The execution also displayed two SlowAPI dependency deprecation warnings. These warnings did not cause test failures.

## 10. Evidence Register

Screenshots are maintained in the repository under the following directories:

| Evidence Directory | Description |
|---|---|
| `evidence/01-authentication/` | User registration and login |
| `evidence/02-bola/` | Conversation ownership verification |
| `evidence/03-agent-security/` | Agent authorization and chat testing |
| `evidence/04-llm-validation/` | LLM service failure handling |
| `evidence/05-automated-tests/` | Automated security test results |

Additional BOLA finding screenshots are available in:

`security/reports/`

The existing automated-test screenshot is historical evidence and does not represent the latest 14-test execution.

## 11. Limitations

- Testing was performed in a local development environment.
- The assessment covered the documented test scenarios, not every possible attack vector.
- Prompt injection defenses were tested against selected scenarios only.
- Indirect prompt injection was not applicable to the current implementation because it does not ingest external documents, web content, or retrieval-based content.
- Tool-output handling was tested for untrusted-data framing using a mocked LLM; this does not establish resilience against all malicious tool outputs or real-model behavior.
- No production deployment or external infrastructure assessment was performed.
- The LLM service failure screenshot documents HTTP 502 error handling; it is not, by itself, evidence of a security vulnerability.

## 12. Recommendations and Future Work

- Expand automated authorization test coverage.
- Add additional agent tools with explicit permission policies.
- Extend prompt-injection testing against a real LLM.
- Reassess indirect prompt injection if external content ingestion is introduced.
- Expand testing of malformed and adversarial tool outputs.
- Improve malformed LLM response handling.
- Add more comprehensive security regression tests.
- Perform additional security testing before any production deployment.

## 13. Conclusion

The assessment identified two BOLA vulnerabilities during initial testing. Both were remediated and successfully retested.

The application also demonstrated the expected behavior in the documented agent authorization, unauthorized tool argument, cross-user conversation access, and normal chat scenarios.

The latest automated test suite completed with 14 passing tests and no test failures.

This project demonstrates practical experience in API security assessment, vulnerability remediation, evidence collection, automated security testing, and LLM agent security controls.

---

**Disclaimer:** This report documents an educational security assessment of a locally developed application. The results apply only to the tested environment and scenarios. They should not be interpreted as a guarantee of complete application security.
