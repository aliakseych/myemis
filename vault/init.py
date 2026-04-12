import os
import argparse

from hvac import Client


parser = argparse.ArgumentParser(description="Hashicorp Vault init-er")
parser.add_argument(
    "--certificate", "-c",
    default="./certs/vault/vault.crt"
)
parser.add_argument(
    "--seal", "-s",
    action="store_true"
)
args = parser.parse_args()

client = Client(
    url="https://127.0.0.1:8200",
    verify=args.certificate
)

is_initialized = client.sys.is_initialized()
is_sealed = client.sys.is_sealed()

if is_initialized and not is_sealed:
    print("✅ Hashicorp Vault is both initialized and unsealed")

elif is_initialized and is_sealed:
    use_local_keys = True if (input("* Use keys from ./tokens? (default=yes, yes/no): ")
                           in ["yes", "YES", "Y", ""]) else False
    keys = []
    if use_local_keys:
        for filename in os.listdir("./tokens"):
            if filename.endswith(".key"):
                with open("./tokens/"+filename, "r") as file:
                    keys.append(file.read().strip())
    else:
        key_count = 1
        while True:
            key = input(f"? Input key {key_count} ? ('stop' to stop): ")
            if key == "stop":
                break

            keys.append(key)
            key_count += 1

    client.sys.submit_unseal_keys(keys)

    if client.sys.is_sealed():
        print("(!) Succesfully unsealed!")

elif not is_initialized:
    print("❌ Hashicorp Vault isn't initialized")

    shares = int(input("* Key shares (default=5): ") or 5)
    threshold = int(input("* Minimal threshold (default=3): ") or 3)

    # Initializing the vault
    result = client.sys.initialize(shares, threshold)
    root_token = result['root_token']
    keys = result['keys']
    client.token = root_token

    print("* Root token:", root_token)

    # Saving the tokens to files
    save_tokens = True if (input("* Save shards? (default=yes, yes/no): ")
                           in ["yes", "YES", "Y", ""]) else False
    if save_tokens:
        for key_i in range(shares):
            with open(f"./tokens/{key_i+1}.key", "a+") as file:
                file.write(keys[key_i])
                file.close()
    else:
        for key_i in range(shares):
            print(f"(KEY {key_i+1}) {keys[key_i]}")

    # Unseal a Vault cluster
    client.sys.submit_unseal_keys(keys)
    print("* Seal status:", client.sys.is_sealed())

    print("\n⚠️ Keep the root token safe - you will need it once to run "
    "setup_approle.py.")
    print("After that, revoke it via setup_approle.py. A new root token can only "
          "be regenerated using the unseal keys.\n")

    # Asking user to create a key-value secret engine
    if 'secret/' not in client.sys.list_mounted_secrets_engines():
        create_kv_engine = True if (input("* Create KV secret engine? "
                                          "(default=yes, yes/no): ")
                               in ["yes", "YES", "Y", ""]) else False

        if create_kv_engine:
            client.sys.enable_secrets_engine(
                backend_type='kv',
                path='secret',
                options={'version': '2'}
            )

if args.seal:
    while not client.is_authenticated():
        client.token = input("* Input root token: ")

    print("* Sealing the vault")
    client.sys.seal()
