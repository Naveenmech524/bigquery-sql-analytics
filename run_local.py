"""Run portable analytics on sample CSVs using Python's built-in SQLite."""
import csv
import json
import re
import sqlite3
from pathlib import Path
BASE = Path(__file__).resolve().parent

def connect():
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    for path in sorted((BASE/'schemas').glob('*.json')):
        fields = json.loads(path.read_text())
        types = {'STRING':'TEXT','DATE':'TEXT','INT64':'INTEGER','NUMERIC':'NUMERIC'}
        columns = ', '.join(f"{f['name']} {types[f['type']]} NOT NULL" for f in fields)
        conn.execute(f'CREATE TABLE {path.stem} ({columns})')
        with (BASE/'data'/f'{path.stem}.csv').open(newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            names = [col['name'] for col in fields]
            conn.executemany(f"INSERT INTO {path.stem} VALUES ({','.join('?' for _ in names)})", ([row[n] for n in names] for row in reader))
    return conn

def query(conn, name):
    sql = (BASE/'sql'/f'{name}.sql').read_text()
    # Convert only qualified table references and date-to-string cast for SQLite.
    sql = re.sub(r'`PROJECT_ID\.retail_analytics\.(\w+)`', r'\1', sql)
    sql = re.sub(r'AS STRING\)', 'AS TEXT)', sql)
    return [dict(row) for row in conn.execute(sql)]

def main():
    output = BASE/'example_output'
    output.mkdir(exist_ok=True)
    with connect() as conn:
        for p in sorted((BASE/'sql').glob('*.sql')):
            if p.name.startswith(('00_', '13_')):
                continue
            rows = query(conn, p.stem)
            (output/f'{p.stem}.json').write_text(json.dumps(rows, indent=2)+'\n')
            print(f'{p.stem}: {len(rows)} result rows')

if __name__ == '__main__':
    main()
