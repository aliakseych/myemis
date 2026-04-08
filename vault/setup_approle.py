import os
import argparse

from hvac import Client


parser = argparse.ArgumentParser(description="Hashicorp Vault AppRole + Transit setup")
parser.add_argument(
    "--certificate", "-c",
    required=False,
    default="./certs/vault.crt"
)
args = parser.parse_args()

client = Client(
    url="https://127.0.0.1:8200",
    verify=args.certificate
)

# - - - AUTH WITH ROOT TOKEN - - -

while not client.is_authenticated():
    client.token = input("* Input root token: ")

print("✅ Authenticated as root")

# - - - ENABLE ENGINES - - -

mounted = client.sys.list_mounted_secrets_engines()

if "transit/" not in mounted:
    client.sys.enable_secrets_engine(backend_type="transit", path="transit")
    print("* Enabled Transit secrets engine")
else:
    print("* Transit already enabled")

if "secret/" not in mounted:
    client.sys.enable_secrets_engine(
        backend_type="kv",
        path="secret",
        options={"version": "2"}
    )
    print("* Enabled KV v2 secrets engine")
else:
    print("* KV already enabled")

# - - - ENABLE APPROLE AUTH - - -

auth_methods = client.sys.list_auth_methods()
if "approle/" not in auth_methods:
    client.sys.enable_auth_method(method_type="approle")
    print("* Enabled AppRole auth method")
else:
    print("* AppRole already enabled")

# - - - TRANSIT ENCRYPTION KEY - - -

try:
    client.secrets.transit.read_key(name="user-passwords")
    print("* Transit key 'user-passwords' already exists")
except Exception:
    client.secrets.transit.create_key(name="user-passwords", key_type="aes256-gcm96")
    print("* Created Transit key 'user-passwords'")

# - - - POLICY - - -

policy = """
path "secret/data/users/*" {
  capabilities = ["create", "read", "update", "delete"]
}

path "secret/metadata/users/*" {
  capabilities = ["delete"]
}

path "secret/data/infrastructure/*" {
  capabilities = ["read"]
}

path "transit/encrypt/user-passwords" {
  capabilities = ["update"]
}

path "transit/decrypt/user-passwords" {
  capabilities = ["update"]
}

path "auth/token/renew-self" {
  capabilities = ["update"]
}
"""

client.sys.create_or_update_policy(name="myemis-app", policy=policy)
print("* Created policy 'myemis-app'")

# - - - APPROLE ROLE - - -

client.auth.approle.create_or_update_approle(
    role_name="myemis-app",
    token_policies=["myemis-app"],
    token_ttl="1h",
    token_max_ttl="24h",
)
print("* Created AppRole 'myemis-app'")

role_id = client.auth.approle.read_role_id(role_name="myemis-app")["data"]["role_id"]
secret_id = client.auth.approle.generate_secret_id(role_name="myemis-app")["data"]["secret_id"]

print(f"\n* Role ID:   {role_id}")
print(f"* Secret ID: {secret_id}")

# - - - REDIS PASSWORD IN VAULT - - -

redis_password = input("\n* Enter Redis password to store in Vault: ")
client.secrets.kv.v2.create_or_update_secret(
    path="infrastructure/redis",
    secret={"password": redis_password}
)
print("* Stored Redis password at secret/data/infrastructure/redis")

# - - - SAVE TO .env LINES - - -

save = True if (input("\n* Append role_id and secret_id to ../.env? (default=yes, yes/no): ")
                in ["yes", "YES", "Y", ""]) else False

if save:
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    with open(env_path, "a") as f:
        f.write(f"\nHC_VAULT_ROLE_ID={role_id}\n")
        f.write(f"HC_VAULT_SECRET_ID={secret_id}\n")
    print("* Appended to .env")
else:
    print("\n=== Add to .env ===")
    print(f"HC_VAULT_ROLE_ID={role_id}")
    print(f"HC_VAULT_SECRET_ID={secret_id}")
