from datetime import datetime

def create_user_doc(name: str, email: str, password: str, role: str = "student") -> dict:
    """Create a MongoDB user document dictionary."""
    return {
        "name": name,
        "email": email.lower().strip(),
        "password": password,  # Stored in plain text per explicit prompt instructions
        "role": role,
        "created_at": datetime.utcnow()
    }
