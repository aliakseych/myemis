import base64
import time

from hvac import Client


class VaultClient:
    """Hashicorp Vault Client."""

    _TOKEN_REFRESH_BUFFER_SEC = 60  # renew token 60s before expiry

    def __init__(self, url: str, role_id: str, secret_id: str, verify_ssl: bool | str):
        self._url = url
        self._role_id = role_id
        self._secret_id = secret_id
        self._verify_ssl = verify_ssl
        self._token_expire_at: float = 0
        self.client = Client(url=url, verify=verify_ssl)
        self._authenticate()

    # - - - AUTH - - -

    def _authenticate(self) -> None:
        """Login via AppRole and store token expiry time."""
        response = self.client.auth.approle.login(
            role_id=self._role_id,
            secret_id=self._secret_id
        )
        auth = response["auth"]
        self.client.token = auth["client_token"]
        self._token_expire_at = time.monotonic() + auth["lease_duration"]

    def _ensure_auth(self) -> None:
        """Renew token if close to expiry, re-authenticate if renewal fails."""
        if time.monotonic() < self._token_expire_at - self._TOKEN_REFRESH_BUFFER_SEC:
            return
        try:
            response = self.client.auth.token.renew_self()
            self._token_expire_at = time.monotonic() + response["auth"]["lease_duration"]
        except Exception:
            self._authenticate()

    # - - - TRANSIT (password encryption) - - -

    def encrypt_password(self, plaintext: str) -> str:
        """Encrypt a password using Vault Transit. Returns ciphertext string."""
        self._ensure_auth()
        encoded = base64.b64encode(plaintext.encode()).decode()
        response = self.client.secrets.transit.encrypt_data(
            name="user-passwords",
            plaintext=encoded
        )
        return response["data"]["ciphertext"]

    def decrypt_password(self, ciphertext: str) -> str:
        """Decrypt a Transit ciphertext. Returns plaintext string."""
        self._ensure_auth()
        response = self.client.secrets.transit.decrypt_data(
            name="user-passwords",
            ciphertext=ciphertext
        )
        return base64.b64decode(response["data"]["plaintext"]).decode()

    # - - - KV - - -

    def create_secret(self, path: str, secret: dict) -> None:
        """Create or update a KV secret."""
        self._ensure_auth()
        self.client.secrets.kv.v2.create_or_update_secret(path=path, secret=secret)

    def get_secret(self, path: str) -> dict:
        """Read a KV secret."""
        self._ensure_auth()
        response = self.client.secrets.kv.read_secret_version(path=path)
        return response["data"]["data"]

    def delete_secret(self, path: str) -> None:
        """Permanently delete all versions of a KV secret."""
        self._ensure_auth()
        self.client.secrets.kv.v2.delete_metadata_and_all_versions(path=path)