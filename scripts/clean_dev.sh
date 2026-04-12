#!/bin/bash

read -p "(?) Are you sure? (Y/N) " confirm1

read -p "(?) Really? (Y/N) " confirm2

read -p "(?) This is a destructive actions, you know? (Y/N) " confirm3

if [[ "$confirm1" == [Yy]* && "$confirm2" == [Yy]* && "$confirm3" == [Yy]* ]]; then

  echo "* Cleaning the certs"
  rm ./certs/redis/*.key ./certs/redis/*.crt
  rm ./certs/vault/*.key ./certs/vault/*.crt

  echo "* Cleaning the keys"
  rm ./vault/tokens/*.key

  echo "* Cleaning the vault data (file)"
  rm -rf ./vault/file/core ./vault/file/logical ./vault/file/sys

  echo "* Stopping all the containers and removing mounts"
  docker compose -f docker-compose.dev.yaml down -v

else
  echo "Canceled"
  exit 1
fi
