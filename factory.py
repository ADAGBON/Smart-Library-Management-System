from models import User, Student, Teacher


# ── Factory Pattern ───────────────────────────────────────────────────────────

class UserFactory:
    _roles = {
        "student": Student,
        "teacher": Teacher,
    }

    @staticmethod
    def create(role: str, user_id: str, name: str, email: str) -> User:
        key = role.lower().strip()
        cls = UserFactory._roles.get(key)
        if cls is None:
            supported = ", ".join(UserFactory._roles)
            raise ValueError(f"Unknown role '{role}'. Supported roles: {supported}.")
        return cls(user_id=user_id, name=name, email=email)
