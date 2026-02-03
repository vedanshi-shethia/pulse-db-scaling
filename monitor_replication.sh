#!/bin/bash

# Configuration
MASTER_CONTAINER="postgres_master"
DB_USER="user"
DB_NAME="mydatabase"

echo "Checking Replication Status (Ctrl+C to stop)..."
echo "------------------------------------------------"

while true; do
  clear
  echo "Timestamp: $(date)"
  echo "------------------------------------------------"
  

  docker exec -t $MASTER_CONTAINER psql -U $DB_USER -d $DB_NAME -c "
  SELECT
    application_name AS replica,
    sync_state, -- Tells you if it is 'async' or 'sync'
    state,
    pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)) AS lag_readable,
    CASE 
      WHEN pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) = 0 THEN 'Synced'
      ELSE 'Replicating'
    END AS status
  FROM pg_stat_replication;"

  echo "------------------------------------------------"
  echo "Note: lag_bytes should ideally be 0 or very low."
  
  sleep 5
done