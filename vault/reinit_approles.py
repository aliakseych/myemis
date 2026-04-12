import os
import base64
import tomllib
import argparse

from hvac import Client


parser = argparse.ArgumentParser(
    description="Re-create Vault AppRoles and policies from config files in vault/"
                "config/approles/"
)
parser.add_argument("--certificate", "-c", default="./certs/vault/vault.crt")
args = parser.parse_args()

client = Client(url="https://127.0.0.1:8200", verify=args.certificate)


# - - - AUTH (root token or temporary one from Shamir keys) - - -

def pad_base64(data):
    """Adds missing '=' padding to a Base64 string."""
    missing_padding = len(data) % 4
    if missing_padding:
        data += '=' * (4 - missing_padding)
    return data

def decode_vault_token(encoded_token, otp):
    # 1. Add missing padding to both strings
    token_padded = pad_base64(encoded_token)
    otp_padded = pad_base64(otp)

    # 2. Decode from base64 into bytes
    token_bytes = base64.b64decode(token_padded)
    otp_bytes = base64.b64decode(otp_padded)

    # 3. XOR the bytes together
    # Zip the two byte sequences and XOR each pair
    decoded_bytes = bytes(a ^ b for a, b in zip(token_bytes, otp_bytes))

    # 4. Convert the result back to a UTF-8 string
    return decoded_bytes.decode('utf-8')

def generate_root_token_from_shards(shards: list[str]) -> str:
    """Generate a temporary root token using unseal shard shards, then return it.

    The token is single-use for this script — revoke it when done.
    """

    # STEP 2: generate OTP (16 bytes base64)
    otp = base64.b64encode(os.urandom(20)).decode()

    # STEP 3: start root generation
    start_resp = client.sys.start_root_token_generation(otp=otp)

    nonce = start_resp["nonce"]
    print(f"[+] Nonce: {nonce}")
    print(f"[+] OTP: {otp}")

    # STEP 4: submit unseal keys (quorum)
    encoded_token = None

    for shard in shards:
        resp = client.sys.generate_root(
            key=shard,
            nonce=nonce
        )

        print(f"Progress: {resp['progress']}/{resp['required']}")

        if resp.get("complete"):
            encoded_token = resp["encoded_token"]
            break

    if not encoded_token:
        raise Exception("Root generation did not complete")

    print(f"[+] Encoded token: {encoded_token}")

    # STEP 5: decode token using OTP
    # adding padding
    decoded_bytes = base64.b64decode(pad_base64(encoded_token))

    # XOR decode (Vault logic)
    otp_bytes = otp.encode()
    root_token_bytes = bytes(
        b ^ otp_bytes[i % len(otp_bytes)]
        for i, b in enumerate(decoded_bytes)
    )

    decoded_root_token = root_token_bytes.decode()

    print(f"[+] ROOT TOKEN: {decoded_root_token}")

    return decoded_root_token

use_shamir = input("* Use Shamir key shards to generate a temporary root token? "
                   "(default=yes, yes/no): ")
use_shamir = use_shamir in ["yes", "YES", "y", ""]

if use_shamir:
    use_local = input("* Load shards from ./tokens/*.key files? (default=yes, "
                      "yes/no): ")
    use_local = use_local in ["yes", "YES", "y", ""]

    keys = []
    if use_local:
        token_dir = os.path.join(os.path.dirname(__file__), "tokens")
        for filename in sorted(os.listdir(token_dir)):
            if filename.endswith(".key"):
                with open(os.path.join(token_dir, filename)) as f:
                    keys.append(f.read().strip())
        print(f"* Loaded {len(keys)} shard(s) from ./tokens/")
    else:
        key_count = 1
        while True:
            key = input(f"? Input shard {key_count} ('stop' to stop): ")
            if key == "stop":
                break
            keys.append(key)
            key_count += 1

    root_token = generate_root_token_from_shards(keys)
    client.token = root_token
    print("* Temporary root token generated")
else:
    while not client.is_authenticated():
        client.token = input("* Input root token: ")
    root_token = client.token


# - - - LOAD AND APPLY CONFIGS - - -

config_dir = os.path.join(os.path.dirname(__file__), "config", "approles")
config_files = sorted(f for f in os.listdir(config_dir) if f.endswith(".toml"))

if not config_files:
    print("No .toml configs found in vault/config/approles/")
    exit(1)

results = []

for filename in config_files:
    path = os.path.join(config_dir, filename)
    with open(path, "rb") as f:
        config = tomllib.load(f)

    role_name      = config["role_name"]
    env_prefix     = config["env_prefix"]
    token_ttl      = config["token_ttl"]
    token_max_ttl  = config["token_max_ttl"]
    policy_name    = config["policy"]["name"]
    policy_content = config["policy"]["content"]

    client.sys.create_or_update_policy(name=policy_name, policy=policy_content)
    print(f"* Policy '{policy_name}' applied")

    client.auth.approle.create_or_update_approle(
        role_name=role_name,
        token_policies=[policy_name],
        token_ttl=token_ttl,
        token_max_ttl=token_max_ttl,
    )
    print(f"* AppRole '{role_name}' applied")

    role_id   = client.auth.approle.read_role_id(role_name=role_name)["data"]["role_id"]
    secret_id = client.auth.approle.generate_secret_id(
        role_name=role_name)["data"]["secret_id"]

    results.append({
        "role_name":  role_name,
        "env_prefix": env_prefix,
        "role_id":    role_id,
        "secret_id":  secret_id,
    })

# - - - REVOKE TEMPORARY TOKEN - - -

if use_shamir:
    client.auth.token.revoke_self()
    print("* Temporary root token revoked")

# - - - PRINT CREDENTIALS - - -

print("\n=== Add to .env ===")
for r in results:
    print(f"{r['env_prefix']}_ROLE_ID={r['role_id']}")
    print(f"{r['env_prefix']}_SECRET_ID={r['secret_id']}")