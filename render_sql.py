"""Render project placeholders without modifying original SQL files."""
import argparse
import re
from pathlib import Path
BASE=Path(__file__).resolve().parent
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--project',required=True)
    args=p.parse_args()
    if not re.fullmatch(r'[a-z][a-z0-9-]{4,28}[a-z0-9]',args.project):
        p.error('Use a standard 6–30 character Google Cloud project ID.')
    out=BASE/'rendered_sql';out.mkdir(exist_ok=True)
    for path in (BASE/'sql').glob('*.sql'):
        (out/path.name).write_text(path.read_text().replace('PROJECT_ID',args.project))
    print(f'Rendered SQL in {out}')
