from typing import cast

from passlib.hash import argon2


class Hasher:
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return cast(bool, argon2.verify(plain_password, hashed_password))

    @staticmethod
    def get_password_hash(password: str) -> str:
        return cast(str, argon2.hash(password))
