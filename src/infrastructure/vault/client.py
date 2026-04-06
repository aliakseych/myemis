from hvac import Client


class VaultClient:
    """Hashicorp Vault Client."""

    def __init__(self, url: str, token: str, verify_ssl: str | bool = False):
        """Initializing the client."""
        self.client = Client(
            url=url,
            token=token,
            verify=verify_ssl
        )

        if not self.client.is_authenticated():
            raise Exception("Can't authenticate to Hashicorp Vault")

    def create_secret(self, path: str, secret: dict) -> None:
        """Creating the secret (kv)."""
        self.client.secrets.kv.v2.create_or_update_secret(
            path=path,
            secret=secret,
        )

    def get_secret(self, path: str) -> dict:
        """Getting the secret (value) by key (path)."""
        response = self.client.secrets.kv.read_secret_version(path=path)
        secret = response["data"]["data"]

        return secret

    def delete_secret(self, path: str) -> None:
        """Permanently deleting all versions of a secret."""
        self.client.secrets.kv.v2.delete_metadata_and_all_versions(path=path)
