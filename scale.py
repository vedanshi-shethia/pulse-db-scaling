import psycopg2
import subprocess
import time

def measure_scale_time(target_count):
    # Connection to Master (Directly or via PgBouncer)
    db_uri = "host=localhost port=6432 dbname=master_db user=user password=password"
    
    # 1. Get current count of active slots
    def get_streaming_count():
        try:
            conn = psycopg2.connect(db_uri)
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM pg_stat_replication WHERE state = 'streaming';")
            count = cur.fetchone()[0]
            conn.close()
            return count
        except:
            return 0

    initial_count = get_streaming_count()
    print(f"📈 Current streaming replicas: {initial_count}")
    print(f"🚀 Scaling up to {target_count} replicas...")

    # 2. Start the timer and trigger Docker Scale
    start_time = time.time()
    subprocess.run(["docker", "compose", "up", "-d", "--scale", f"postgres-replica={target_count}"])

    # 3. Poll the Master until the count increases
    while True:
        current_count = get_streaming_count()
        
        if current_count >= target_count:
            end_time = time.time()
            duration = end_time - start_time
            print(f"\n✨ Success! All {target_count} replicas are now streaming.")
            print(f"⏱️ Total Scaling Time: {duration:.2f} seconds")
            break
        
        elapsed = time.time() - start_time
        print(f"⏳ Waiting... {current_count}/{target_count} active (Elapsed: {elapsed:.1f}s)", end="\r")
        time.sleep(1)

if __name__ == "__main__":
    # If you currently have 2, try scaling to 3
    measure_scale_time(3)