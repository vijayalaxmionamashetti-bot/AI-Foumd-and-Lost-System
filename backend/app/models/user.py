from datetime import datetime
from typing import Optional

def create_user_doc(name: str, email: str, password: str, role: str = "student") -> dict:
    return {
        "name": name,
        "email": email,
        "password": password,  # Plain text as explicitly requested
        "role": role,
        "created_at": datetime.utcnow()
    }
