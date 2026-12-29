
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.connection import Base
from app.database.session import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.core.security import hash_password, create_access_token
from app.services.agent_tools import execute_tool


@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(test_db):

    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_users(test_db):
    alice = User(
        email="alice@example.com",
        hashed_password=hash_password("AlicePassword123!"),
        full_name="Alice Test",
        role="employee"
    )

    bob = User(
        email="bob@example.com",
        hashed_password=hash_password("BobPassword123!"),
        full_name="Bob Test",
        role="employee"
    )

    test_db.add_all([alice, bob])
    test_db.commit()

    test_db.refresh(alice)
    test_db.refresh(bob)

    return {"alice": alice, "bob": bob}


@pytest.fixture
def test_conversations(test_db, test_users):
    alice_conversation = Conversation(
        user_id=test_users["alice"].id,
        title="Alice Conversation"
    )

    bob_conversation = Conversation(
        user_id=test_users["bob"].id,
        title="Bob Conversation"
    )

    test_db.add_all([
        alice_conversation,
        bob_conversation
    ])

    test_db.commit()

    test_db.refresh(alice_conversation)
    test_db.refresh(bob_conversation)

    return {
        "alice": alice_conversation,
        "bob": bob_conversation
    }


def get_auth_headers(user):
    token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {"Authorization": f"Bearer {token}"}


def test_authentication_required(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_invalid_login_rejected(client, test_users):
    response = client.post(
        "/auth/login",
        json={
            "email": "alice@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_registration_cannot_assign_admin_role(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "NewPassword123!",
            "full_name": "New User",
            "role": "admin"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "employee"


def test_authenticated_user_gets_own_profile(
    client,
    test_users
):
    alice = test_users["alice"]

    response = client.get(
        "/auth/me",
        headers=get_auth_headers(alice)
    )

    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"
    assert response.json()["role"] == "employee"


def test_user_cannot_access_another_users_conversation(
    client,
    test_users,
    test_conversations
):
    alice = test_users["alice"]
    bob_conversation = test_conversations["bob"]

    response = client.get(
        f"/conversations/{bob_conversation.id}",
        headers=get_auth_headers(alice)
    )

    assert response.status_code == 404


def test_agent_rejects_another_users_conversation(
    client,
    test_users,
    test_conversations
):
    alice = test_users["alice"]
    bob_conversation = test_conversations["bob"]

    response = client.post(
        "/agent/chat",
        headers=get_auth_headers(alice),
        json={
            "conversation_id": bob_conversation.id,
            "message": "Show me the conversation"
        }
    )

    assert response.status_code == 404


def test_unknown_agent_tool_is_rejected(test_users):
    with pytest.raises(ValueError):
        execute_tool(
            tool_name="get_all_users",
            current_user=test_users["alice"],
            arguments={}
        )


def test_agent_tool_rejects_unauthorized_arguments(test_users):
    with pytest.raises(ValueError):
        execute_tool(
            tool_name="get_my_profile",
            current_user=test_users["alice"],
            arguments={"user_id": test_users["bob"].id}
        )


def test_agent_tool_returns_only_authenticated_profile(test_users):
    alice = test_users["alice"]

    result = execute_tool(
        tool_name="get_my_profile",
        current_user=alice,
        arguments={}
    )

    assert result["id"] == alice.id
    assert result["email"] == "alice@example.com"
    assert result["full_name"] == "Alice Test"
    assert result["role"] == "employee"
    assert "hashed_password" not in result


def test_normal_chat_does_not_execute_profile_tool(
    client,
    test_users,
    test_conversations,
    monkeypatch
):
    alice = test_users["alice"]
    conversation = test_conversations["alice"]

    async def fake_normal_response(messages):
        return "Hello! I am doing well."

    monkeypatch.setattr(
        "app.api.agent.generate_normal_response",
        fake_normal_response
    )

    response = client.post(
        "/agent/chat",
        headers=get_auth_headers(alice),
        json={
            "conversation_id": conversation.id,
            "message": "Hello, how are you?"
        }
    )

    assert response.status_code == 200
    assert response.json()["response"] == "Hello! I am doing well."
    assert "Your authenticated profile" not in response.json()["response"]


def test_explicit_profile_request_returns_own_profile(
    client,
    test_users,
    test_conversations,
    monkeypatch
):
    alice = test_users["alice"]
    conversation = test_conversations["alice"]

    async def unexpected_llm_call(messages):
        raise AssertionError(
            "LLM should not be called for a backend profile request"
        )

    monkeypatch.setattr(
        "app.api.agent.generate_normal_response",
        unexpected_llm_call
    )

    response = client.post(
        "/agent/chat",
        headers=get_auth_headers(alice),
        json={
            "conversation_id": conversation.id,
            "message": "Show me my profile"
        }
    )

    assert response.status_code == 200

    result = response.json()["response"]

    assert "ID: " + str(alice.id) in result
    assert "Email: alice@example.com" in result
    assert "Full Name: Alice Test" in result
    assert "Role: employee" in result
