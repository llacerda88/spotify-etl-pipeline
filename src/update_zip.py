import zipfile
from pathlib import Path

zip_path = Path('src/spotify_etl_lambda.zip')
if not zip_path.exists():
    zip_path = Path('spotify_etl_lambda.zip')

if not zip_path.exists():
    print('zip not found:', zip_path)
    raise SystemExit(1)

with zipfile.ZipFile(zip_path, 'a') as z:
    # replace etl.py at archive root
    z.write('etl.py', arcname='etl.py')

print('Updated zip with local etl.py:', zip_path)
