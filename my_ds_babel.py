import pandas as pd
import sqlite3
import urllib.request
import os
from io import StringIO
import warnings
warnings.filterwarnings('ignore', category=UserWarning)

def sql_to_csv(database, table_name):
    conn = sqlite3.connect(database)
    query = f"SELECT * FROM {table_name}"
    df = pd.read_sql_query(query, conn)
    print(df)
    
    return df.to_csv(index=False, line_terminator='\n').rstrip('\n')

def csv_to_sql(csv_content, database, table_name):
    conn = sqlite3.connect(database)
    cur = conn.cursor()

     # Convert DataFrame to CSV buffer if needed
    if isinstance(csv_content, pd.DataFrame):
        csv_buffer = StringIO()
        csv_content.to_csv(csv_buffer, index=False)
        csv_content = csv_buffer

    csv_content.seek(0)
    lines = csv_content.read().strip().split("\n")

    raw_cols = lines[0].split(",")
    cols = [f'"{c}"' for c in raw_cols]

    #create table if it doesn't exist
    create_sql = f'Create Table If Not Exists "{table_name}" ({",".join(cols)})'
    cur.execute(create_sql)

    insert_values = ",".join("?" for _ in raw_cols)
    col_list = ",".join(f'"{c}"' for c in raw_cols)
    insert_sql = f"Insert into {table_name} ({col_list}) Values ({insert_values})"

    for line in lines[1:]:
        if not line.strip():
            continue

        values = line.split(",")
        cur.execute(insert_sql, values)

    conn.commit()
    conn.close()


def main():
    
    FAULT_LINES_URL = "https://storage.googleapis.com/qwasar-public/track-ds/all_fault_line.db"
    local_db = 'all_fault_line.db'

    # Only download if we don't already have it
    if not os.path.exists(local_db):
        urllib.request.urlretrieve(FAULT_LINES_URL, local_db)

    table_name = 'fault_lines'
    csv_file = sql_to_csv(local_db, table_name)
    with open(f'list_{table_name}.csv', 'w') as f:
        f.write(csv_file)
    # ====================================================================================

    csv_url = "https://storage.googleapis.com/qwasar-public/track-ds/list_volcano.csv"
    csv_content = StringIO(csv_url)
    csv_to_sql(csv_content, 'list_volcano.db', 'volcanos')

if __name__ == "__main__":
    main()