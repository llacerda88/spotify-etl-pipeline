import argparse
import os
import pandas as pd
import boto3
from io import StringIO
import datetime
import sys
from pathlib import Path

# --- Configurações (AJUSTE AQUI) ---
# O nome do seu bucket S3 recém-criado na AWS (spotify-etl-lucas)
S3_BUCKET_NAME = 'spotify-etl-lucas' 
S3_OUTPUT_FOLDER = 'processed-data' 
# Caminho relativo para o arquivo CSV
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE_PATH = str(BASE_DIR / 'data' / 'Popular_Spotify_Songs.csv')
AWS_REGION = 'sa-east-1' # Região de São Paulo
# -----------------------------------

def load_csv_with_fallback(file_path):
    """Load CSV with encoding fallback to handle non-UTF8 files."""
    encodings = [None, "utf-8", "utf-8-sig", "latin-1", "cp1252"]
    last_exc = None
    for enc in encodings:
        try:
            if enc is None:
                return pd.read_csv(file_path)
            return pd.read_csv(file_path, encoding=enc)
        except UnicodeDecodeError as e:
            last_exc = e
            continue
        except FileNotFoundError:
            raise
    raise last_exc or UnicodeDecodeError("unknown", b"", 0, 1, "encoding")

def extract_data(file_path):
    print(f"Extraindo dados de: {file_path}")
    try:
        df = load_csv_with_fallback(file_path)
        return df
    except FileNotFoundError:
        print(f"❌ ERRO: Arquivo não encontrado em {file_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERRO ao ler CSV: {e}", file=sys.stderr)
        sys.exit(1)

def transform_data(df):
    print("Iniciando a transformação dos dados...")
    
    # 1. Limpeza: Remover duplicatas
    df_clean = df.drop_duplicates()
    
    # 2. Padronização: Renomear colunas para snake_case
    df_clean.columns = (df_clean.columns
                        .str.replace(' ', '_', regex=False)
                        .str.lower())
                        
    # 3. Adicionar Metadados: Timestamp de processamento
    df_clean['processing_timestamp'] = pd.to_datetime('now', utc=True)
    
    print(f"Linhas antes: {len(df)}. Linhas processadas: {len(df_clean)}")
    return df_clean

def get_s3_client(region, profile_name=None):
    """Return a boto3 S3 client using an optional named profile."""
    try:
        if profile_name:
            session = boto3.Session(profile_name=profile_name, region_name=region)
        else:
            session = boto3.Session(region_name=region)
        return session.client('s3')
    except Exception as e:
        raise


def load_to_s3(df, bucket_name, s3_folder, region, profile_name=None):
    date_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    s3_key = f"{s3_folder}/spotify_songs_processed_{date_str}.csv"
    
    print(f"Carregando {len(df)} registros para s3://{bucket_name}/{s3_key}")
    
    # Inicializa o cliente S3
    try:
        s3_client = get_s3_client(region, profile_name=profile_name)
        # Test credentials
        s3_client.head_bucket(Bucket=bucket_name)
    except Exception as e:
        print(f"❌ ERRO: Não foi possível conectar ao bucket S3.", file=sys.stderr)
        print(f"   Verifique se:", file=sys.stderr)
        print(f"   1. AWS_ACCESS_KEY_ID e AWS_SECRET_ACCESS_KEY estão configuradas", file=sys.stderr)
        print(f"   2. O bucket '{bucket_name}' existe na região '{region}'", file=sys.stderr)
        print(f"   3. Suas credenciais têm permissão para acessar o bucket", file=sys.stderr)
        print(f"   Detalhes: {e}", file=sys.stderr)
        return
    
    # Converte o DataFrame para CSV na memória
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    
    # Faz o upload
    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key=s3_key,
            Body=csv_buffer.getvalue()
        )
        print("✅ Upload para S3 concluído com sucesso!")
        print(f"Arquivo S3 criado: s3://{bucket_name}/{s3_key}")
    except Exception as e:
        print(f"❌ ERRO ao fazer upload: {e}", file=sys.stderr)


def main(input_file=None, bucket=None, folder=None, region=None, profile=None):
    """Main function for ETL pipeline. Can be called from Lambda or CLI."""
    input_file = input_file or INPUT_FILE_PATH
    bucket = bucket or S3_BUCKET_NAME
    folder = folder or S3_OUTPUT_FOLDER
    region = region or AWS_REGION
    profile = profile or os.getenv('AWS_PROFILE')

    # 1. Extract
    data_frame = extract_data(input_file)

    # 2. Transform
    data_transformed = transform_data(data_frame)

    # 3. Load
    load_to_s3(data_transformed, bucket, folder, region, profile_name=profile)

    print("\n--- Pipeline ETL Finalizado ---")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='ETL script for Spotify CSV -> S3')
    parser.add_argument('--input', '-i', default=INPUT_FILE_PATH, help='Path to input CSV')
    parser.add_argument('--bucket', '-b', default=S3_BUCKET_NAME, help='S3 bucket name')
    parser.add_argument('--folder', '-f', default=S3_OUTPUT_FOLDER, help='S3 folder/key prefix')
    parser.add_argument('--region', '-r', default=AWS_REGION, help='AWS region')
    parser.add_argument('--profile', '-p', default=os.getenv('AWS_PROFILE'), help='AWS profile name (optional)')

    args = parser.parse_args()
    main(input_file=args.input, bucket=args.bucket, folder=args.folder, region=args.region, profile=args.profile)


def lambda_handler(event, context):
    """AWS Lambda handler that calls the local `main()` ETL function.

    This function is intentionally thin — it calls `main()` and returns a
    simple status object for compatibility with Lambda invocations.
    """
    # Call the pipeline. If your pipeline needs to read data from the event
    # you can parse `event` here and forward parameters to `main()`.
    main()

    return {
        'statusCode': 200,
        'body': 'Spotify ETL pipeline executado com sucesso e enviado para S3!'
    }
