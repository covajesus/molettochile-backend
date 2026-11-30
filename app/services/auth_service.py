from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def login(self, email: str, password: str) -> dict:
        user = self.users.by_email(email.lower().strip())
        if not user or not verify_password(password, user.hashed_password):
            raise PermissionError("invalid credentials")
        return {
            "token": create_access_token(user.email, user.role),
            "user": {"email": user.email, "name": user.name, "role": user.role},
        }

    def register_shopper(self, name: str, email: str, password: str) -> dict:
        if self.users.by_email(email.lower().strip()):
            raise ValueError("email already used")
        user = User(
            email=email.lower().strip(),
            name=name.strip(),
            hashed_password=hash_password(password),
            role="shopper",
        )
        self.users.save(user)
        return self.login(user.email, password)
