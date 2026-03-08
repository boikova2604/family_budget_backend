"""Tests for password hashing."""

from security.hashing import Hasher


class TestHasher:
    """Test cases for Hasher class."""

    def test_hash_returns_string(self):
        result = Hasher.get_password_hash("testpassword")
        assert isinstance(result, str)
        assert result != "testpassword"

    def test_hash_is_deterministic_different(self):
        """Each hash should be unique (different salt)."""
        h1 = Hasher.get_password_hash("password")
        h2 = Hasher.get_password_hash("password")
        assert h1 != h2

    def test_verify_correct_password(self):
        password = "mysecretpassword"
        hashed = Hasher.get_password_hash(password)
        assert Hasher.verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        hashed = Hasher.get_password_hash("correct_password")
        assert Hasher.verify_password("wrong_password", hashed) is False

    def test_verify_empty_password(self):
        hashed = Hasher.get_password_hash("something")
        assert Hasher.verify_password("", hashed) is False

    def test_hash_different_passwords_differ(self):
        h1 = Hasher.get_password_hash("password1")
        h2 = Hasher.get_password_hash("password2")
        assert Hasher.verify_password("password1", h1) is True
        assert Hasher.verify_password("password2", h2) is True
        assert Hasher.verify_password("password1", h2) is False
