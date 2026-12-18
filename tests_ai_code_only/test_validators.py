import pytest
import validators


@pytest.mark.parametrize(
    "email,expected",
    [
        ("user@example.com", True),
        ("first.last@domain.org", True),
        ("user+tag@sub.domain.mn", True),
        ("invalid-email.com", False),
        ("", False),
        ("user@test.com", False),
        ("admin.test@test.com", False),
        ("@test.com", False),
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    "password,expected",
    [
        ("", "weak"),
        ("abc123", "weak"),
        ("Abc123!", "weak"),
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
        ("!@#$%^&*()", "medium"),
        ("secret12", "strong"),
        ("Passw0rd!", "strong"),
        ("a1b2c3d4e5", "strong"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected
