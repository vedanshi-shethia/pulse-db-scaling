import psycopg2
import random
import time
from datetime import datetime

# Connection config
DB_CONFIG_MASTER = {
    "host": "localhost",
    "port": 6432,
    "database": "master_db",
    "user": "user",
    "password": "password"
}

DB_CONFIG_REPLICA = {
    "host": "localhost",
    "port": 6432,
    "database": "replica_db", # This triggers Round-Robin
    "user": "user",
    "password": "password"
}

def check_sync():
    m_conn = None
    r_conn = None
    
    try:
        m_conn = psycopg2.connect(**DB_CONFIG_MASTER)
        m_conn.autocommit = True
        m_curr = m_conn.cursor()

        print(f"[{datetime.now()}] Starting Sync-Check Loop...")

        while True:
            # 1. Get random ID and Update Master
            m_curr.execute("SELECT id FROM product_wise_net_sales_reports TABLESAMPLE SYSTEM (1) LIMIT 1;")
            res = m_curr.fetchone()
            if not res:
                continue
            
            target_id = res[0]
            new_val = round(random.uniform(100.0, 5000.0), 2)
            
            m_curr.execute("UPDATE product_wise_net_sales_reports SET amount = %s WHERE id = %s", (new_val, target_id))
            print(f"\n[{datetime.now()}] MASTER UPDATED: ID {target_id} -> {new_val}")

            # 2. Check Replicas (We loop a few times to try and hit different replicas via Round-Robin)
            print(f"Checking replication propagation...")
            
            # Small delay for replication travel time (usually milliseconds)
            time.sleep(0.2) 

            for i in range(2): # Try twice to see if we hit different replicas
                try:
                    # Connect to replica pool
                    with psycopg2.connect(**DB_CONFIG_REPLICA) as r_conn:
                        with r_conn.cursor() as r_curr:
                            # Get the ID value AND the internal IP of the replica we are talking to
                            r_curr.execute("SELECT amount, inet_server_addr() FROM product_wise_net_sales_reports WHERE id = %s", (target_id,))
                            replica_res = r_curr.fetchone()
                            
                            if replica_res:
                                r_val, r_ip = replica_res
                                status = "✅ MATCH" if float(r_val) == new_val else "❌ MISMATCH (Lagging)"
                                print(f"   -> REPLICA [{r_ip}]: Value={r_val} | {status}")
                            else:
                                print(f"   -> REPLICA: ID {target_id} not found yet.")
                except Exception as e:
                    print(f"   -> Replica Check Failed: {e}")
            
            time.sleep(3)

    except Exception as e:
        print(f"Main Loop Error: {e}")
    finally:
        if m_conn: m_conn.close()

if __name__ == "__main__":
    check_sync()