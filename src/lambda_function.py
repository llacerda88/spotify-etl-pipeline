# lambda_function.py

import etl
import traceback

def lambda_handler(event, context):
    """
    Função principal que o AWS Lambda chamará.
    Chama a função main() do seu script etl.py
    """
    try:
        etl.main()
        return {
            'statusCode': 200,
            'body': 'Spotify ETL pipeline executado com sucesso e enviado para S3!'
        }
    except Exception as e:
        print(f"ERROR in lambda_handler: {e}")
        traceback.print_exc()
        return {
            'statusCode': 500,
            'body': f'Erro ao executar pipeline: {str(e)}'
        }
