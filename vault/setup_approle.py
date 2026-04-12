import os
import subprocess
import argparse

from hvac import Client


parser = argparse.ArgumentParser(description="Hashicorp Vault one-time app setup")
parser.add_argument("--certificate", "-c", default="./certs/vault/vault.crt")
args = parser.parse_args()

client = Client(url="https://127.0.0.1:8200", verify=args.certificate)

while not client.is_authenticated():
    client.token = input("* Input root token: ")

root_token = client.token

# - - - ENABLE SECRETS ENGINES - - -

mounted = client.sys.list_mounted_secrets_engines()

if "transit/" not in mounted:
    client.sys.enable_secrets_engine(backend_type="transit", path="transit")
    print("* Enabled Transit secrets engine")
else:
    print("* Transit already enabled")

if "secret/" not in mounted:
    client.sys.enable_secrets_engine(
        backend_type="kv", path="secret", options={"version": "2"}
    )
    print("* Enabled KV v2 secrets engine")
else:
    print("* KV already enabled")

# - - - ENABLE APPROLE AUTH - - -

if "approle/" not in client.sys.list_auth_methods():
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

# - - - REDIS PASSWORD IN VAULT - - -

redis_password = input("\n* Enter Redis password to store in Vault: ")
client.secrets.kv.v2.create_or_update_secret(
    path="infrastructure/redis",
    secret={"password": redis_password}
)
print("* Stored Redis password at secret/data/infrastructure/redis")

# - - - APPROLES AND POLICIES (from config files) - - -

print("\n* Setting up AppRoles from config files...")
subprocess.run(
    ["python3", "reinit_approles.py", "-c", args.certificate],
    cwd=os.path.dirname(__file__),
)

# - - - REVOKE ROOT TOKEN - - -

revoke = input("\n* Revoke root token now? This is irreversible. (yes/no): ")
if revoke in ["yes", "YES", "y"]:
    client.auth.token.revoke_self()
    print("* Root token revoked. A new one can only be generated using unseal keys.")
else:
    print("* Root token kept. Consider revoking it manually when setup is complete.")
