import keyring
from keyring.errors import KeyringError, PasswordDeleteError

SERVICE = "PopcornVault"
USERNAME = "tmdb_token"

def load_token() -> str | None:
    try:
        return keyring.get_password(SERVICE, USERNAME)
    except KeyringError:
        return None

def save_token(token: str) -> None:
    keyring.set_password(SERVICE, USERNAME, token)

def delete_token() -> None:
    try:
        keyring.delete_password(SERVICE, USERNAME)
    except PasswordDeleteError:
        pass # nothing saved, nothing to delete