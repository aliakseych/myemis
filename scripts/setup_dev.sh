#!/bin/bash

# Exiting on error
set -e

# Cleaning all prev data
echo "STARTING CLEANUP SEQUENCE"
bash ./scripts/clean_dev.sh

# - - - VAULT CERT - - -
if [ -f "./certs/vault/vault.key" ]; then
  echo "* Found Vault certificate key"
else
  echo "* Generating Vault keypair"
  openssl req -x509 -newkey rsa:4096 -sha256 -days 36500 -nodes \
    -keyout ./certs/vault/vault.key -out ./certs/vault/vault.crt \
    -subj "/CN=vault" \
    -addext "subjectAltName=IP:127.0.0.1,DNS:localhost,DNS:vault"
fi

# - - - REDIS CERT - - -
mkdir -p ./certs/redis
if [ -f "./certs/redis/redis.key" ]; then
  echo "* Found Redis certificate key"
else
  echo "* Generating Redis keypair"
  openssl req -x509 -newkey rsa:4096 -sha256 -days 36500 -nodes \
    -keyout ./certs/redis/redis.key -out ./certs/redis/redis.crt \
    -subj "/CN=redis" \
    -addext "subjectAltName=DNS:redis,DNS:localhost"
fi

echo "* Installing all needed python requirements"

pip3 install -r requirements.txt

# Setting up the docker containers
echo "* Starting docker containers (mongodb, hashicorp vault)"
docker compose -f docker-compose.dev.yaml up -d

# Initialization
echo "* Initializing the vault"
sleep 3 # waiting docker container to start
# initializing, sealing and unsealing to see that keys work
cd vault && python3 init.py -c ../certs/vault/vault.crt --seal
echo "* Sealing and unsealing to see that keys work"
python3 init.py -c ../certs/vault/vault.crt

echo "* Setting up AppRole, Transit engine and app policy"
python3 setup_approle.py -c ../certs/vault/vault.crt