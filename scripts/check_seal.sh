#!/bin/bash

# Running init to check the vault seal status
cd vault && python3 init.py -c ./certs/vault/vault.crt
