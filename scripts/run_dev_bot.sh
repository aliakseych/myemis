#!/bin/bash

# checking if .env exists
if [ ! -f ".env" ]; then
  echo -e "(!) .env doesnt exist in your folder!\nPlease copy .env.sample into .env and fill it with data"
  exit 1
fi

# get all variables from .env
set -e
export $(grep -v '^#' .env | xargs)
export MONGO_URI=mongodb://${MONGO_USERNAME}:${MONGO_PASSWORD}@${MONGO_HOSTS}/${MONGO_DB_NAME}${MONGO_OPTIONS}

# Starting (or checking) docker containers
docker compose -f docker-compose.dev.yaml up -d

# Starting bot with vault certificate for HTTPS connection
python3 -m src bot -c ./certs/vault/vault.crt -r ./certs/redis/redis.crt
