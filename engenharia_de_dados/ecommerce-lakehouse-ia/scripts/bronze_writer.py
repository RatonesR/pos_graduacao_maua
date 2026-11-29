import os
from datetime import datetime, timezone
import io
import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def obter_cliente_s3():
    """Inicializa o cliente S3 apontando para o MinIO."""
    endpoint = os.getenv("MINIO_ENDPOINT", "http://minio:9000")
    access_key = os.getenv("MINIO_ROOT_USER", "lakehouse_admin")
    secret_key = os.getenv("MINIO_ROOT_PASSWORD", "lakehouse_secret_2026")
    region = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
    )


def gravar_tabela_bronze(
    df: pd.DataFrame,
    nome_tabela: str,
    fonte_sistema: str,
    versao_schema: str = "1.0",
) -> str:
    """Adiciona metadados técnicos e grava lote append-only em Parquet no bucket bronze do MinIO."""
    df_enriquecido = df.copy()
    agora_utc = datetime.now(timezone.utc)
    data_particao = agora_utc.strftime("%Y-%m-%d")
    timestamp_arquivo = agora_utc.strftime("%Y%m%dT%H%M%S%fZ")

    df_enriquecido["_ingerido_em"] = agora_utc
    df_enriquecido["_fonte_sistema"] = fonte_sistema
    df_enriquecido["_versao_schema"] = versao_schema

    tabela_arrow = pa.Table.from_pandas(df_enriquecido, preserve_index=False)

    buffer = io.BytesIO()
    pq.write_table(tabela_arrow, buffer, compression="snappy")
    buffer.seek(0)

    bucket = "bronze"
    chave_objeto = f"{nome_tabela}/dia_ingestao={data_particao}/part-{timestamp_arquivo}.parquet"

    s3_client = obter_cliente_s3()
    s3_client.put_object(Bucket=bucket, Key=chave_objeto, Body=buffer.getvalue())

    print(
        f"[BRONZE OK] s3://{bucket}/{chave_objeto} | "
        f"{len(df_enriquecido)} registros | fonte={fonte_sistema}"
    )
    return chave_objeto