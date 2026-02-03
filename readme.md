# PostgreSQL Replication & Migration Stack

This project manages a data migration pipeline from a remote MySQL instance to a local, scaled PostgreSQL cluster using **PgBouncer** for traffic routing.

## 📂 File System Guide

### 1. Infrastructure (Docker & Config)

* **`docker-compose.yml`**: The orchestrator of your stack. It defines the services for the Postgres Master, the scaled Replicas, the PgBouncer gateway, and the Migrator tool.
* **`Dockerfile`**: Contains the instructions to build the custom Python environment used by the `migrator` service to execute the migration logic.
* **`pgbouncer/`**: A directory containing `pgbouncer.ini` (configuration) and `userlist.txt` (authentication). This service acts as the entry point, routing traffic to either the Master or the Replica pool.
* **`setup-master.sh`**: A critical initialization script that runs on the Master database to configure replication permissions and create the `replication_user`.

### Migration & Database Logic

* **`migrate.py`**: The main ETL script. It extracts data from the remote MySQL source and loads it into the PostgreSQL Master via PgBouncer.
* **`db_count.py`**: A utility script to compare row counts between the Master and Replicas to ensure data consistency.
* **`requirements.txt`**: Lists the Python dependencies (like `psycopg2-binary` and `sqlalchemy`) required for the migration and updater scripts.

### Monitoring & Operations

* **`monitor_replication.sh`**: A shell script that queries the Master's `pg_stat_replication` view to provide real-time visibility into replication lag and sync status.
* **`random_updater.py`**: A testing script that performs random updates on the Master and verifies if those changes propagate to the replicas, identifying which replica IP is serving the data.
* **`scale.py`**: Likely a helper script to programmatically manage the scaling of replica containers.

---

## 🚀 Execution Workflow

1. **Stop Local Postgres**: Prevent port `5432` conflicts.
```bash
sudo systemctl stop postgresql

```


2. **Spin Up Stack**: Launch 1 Master, 2 Replicas and 1 PGBouncer.
```bash
docker compose  scale postgres-master=1 postgres-replica=2 pgbouncer=1

```


3. **Run Migration**: Build and execute the ETL process.
```bash
docker compose build migrator
docker compose run --rm migrator

```


4. **Monitor Logs**:
```bash
docker compose logs -f

```



---

## 🛠️ How to Change Credentials or DB Names for Postgress

If you need to change the **Postgres Username** or **Database Name**, you must update them in **three specific places** to keep the "handshake" working:

### Step 1: `docker-compose.yml`

Update the environment variables for the `postgres-master` service:

```yaml
POSTGRES_USER: new_user
POSTGRES_PASSWORD: new_password
POSTGRES_DB: new_database_name

```

### Step 2: `pgbouncer.ini`

PgBouncer must know the new "Internal" name of the database to find it on the Master:

```ini
[databases]
primary_db = host=postgres-master port=5432 dbname=new_database_name
replica_db = host=replica-pool port=5432 dbname=new_database_name

```

### Step 3: `pgbouncer/userlist.txt`

Update this file so PgBouncer allows the new user to log in:

```text
"new_user" "new_password"

```

> **Warning:** After changing these values, you must run `docker compose down -v` to delete the old database volumes, otherwise, Postgres will continue using the old credentials stored in the existing data folders.

---

