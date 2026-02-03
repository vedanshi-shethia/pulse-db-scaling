import pandas as pd
from sqlalchemy import create_engine, text
import os
import time

MYSQL_URL = os.getenv("MYSQL_URL")
PG_URL = os.getenv("PG_URL")
BATCH_SIZE = 1000    # Small enough for your RAM, large enough for speed

def run_migration():
    try:
        mysql_engine = create_engine(f"mysql+pymysql://{MYSQL_URL}")
        pg_engine = create_engine(f"postgresql://{PG_URL}")

        # 1. Get the Bounds (Min and Max ID)
        with mysql_engine.connect() as conn:
            bounds = conn.execute(text("SELECT MIN(id), MAX(id) FROM product_wise_net_sales_reports")).fetchone()
            start_id, end_id = bounds[0], bounds[1]
        
        if start_id is None:
            print("Source table is empty.")
            return

        print(f"🚀 Total range to migrate: ID {start_id} to {end_id}")

        current_id = start_id
        first_chunk = True


        while current_id <= end_id:
            next_id = current_id + BATCH_SIZE
            
            # Use Index-based range query
            query = f"""
                SELECT * FROM product_wise_net_sales_reports 
                WHERE id >= {current_id} AND id < {next_id}
            """
            
            df = pd.read_sql(query, mysql_engine)
            
            if not df.empty:
                # Fix the '0000-00-00' dates
                if 'date' in df.columns:
                    df['date'] = df['date'].replace('0000-00-00', None)

                # Write to Postgres
                # 'replace' only for the very first batch to set up the table
                mode = 'replace' if first_chunk else 'append'
                df.to_sql('product_wise_net_sales_reports', pg_engine, 
                          if_exists=mode, index=False, method='multi')
                
                first_chunk = False
                print(f"✅ Migrated IDs {current_id} to {next_id-1}")
            
            current_id = next_id
            # Small sleep to let your laptop's CPU fans catch up
            time.sleep(0.1)

        print("✨ Entire database migrated successfully!")

    except Exception as e:
        print(f"❌ Error during migration: {e}")

if __name__ == "__main__":
    run_migration()