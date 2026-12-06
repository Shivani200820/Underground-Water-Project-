
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_hashing():
    password = "TestPassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")
    assert verify_password(password, hashed)


def test_wrong_password():
    password = "TestPassword123"

    hashed = hash_password(password)

    assert not verify_password("WrongPassword123", hashed)


def test_jwt_token_creation_and_decoding():
    token = create_access_token(
        user_id=1,
        role="CITIZEN",
    )

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert payload["role"] == "CITIZEN"


def test_invalid_jwt_token():
    payload = decode_access_token("invalid.token.value")

    assert payload is None
