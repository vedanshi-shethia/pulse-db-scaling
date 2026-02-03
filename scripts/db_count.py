import psycopg2

def verify_data_consistency():
    # Connection strings for PgBouncer
    master_uri = "host=localhost port=6432 dbname=master_db user=user password=password"
    replica_uri = "host=localhost port=6432 dbname=replica_db user=user password=password"

    try:
        # Get Master Count
        with psycopg2.connect(master_uri) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM product_wise_net_sales_reports")
                master_count = cur.fetchone()[0]

        # Get Replica Count (PgBouncer will pick one)
        with psycopg2.connect(replica_uri) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM product_wise_net_sales_reports")
                replica_count = cur.fetchone()[0]

        print(f"Master: {master_count} | Replica: {replica_count}")

        if master_count != replica_count:
            diff = master_count - replica_count
            print(f"--- [NOTIFICATION] --- Data Mismatch! Replica is behind by {diff} rows.")
        else:
            print("--- SUCCESS --- Data is perfectly synced.")

    except Exception as e:
        print(f"Error during analysis: {e}")

verify_data_consistency()