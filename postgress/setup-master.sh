#!/bin/bash
set -e

# 1. Update pg_hba.conf to allow replication connections
# This tells the 'bouncer' at the door to let replication_user in.
echo "host replication replication_user 0.0.0.0/0 scram-sha-256" >> "$PGDATA/pg_hba.conf"

# 2. Create the replication user
# We don't create a specific slot here anymore because our Replicas 
# will create their own unique slots on boot.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE USER replication_user WITH REPLICATION ENCRYPTED PASSWORD 'replicapass';
EOSQL