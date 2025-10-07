from passlib.hash import argon2
from typing import cast


class Hasher:
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return cast(bool, argon2.verify(plain_password, hashed_password))

    @staticmethod
    def get_password_hash(password: str) -> str:
        return cast(str, argon2.hash(password))
