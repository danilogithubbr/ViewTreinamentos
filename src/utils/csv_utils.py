import pandas as pd
import gc

def processar_csv_lotes(csv_path: str, progress_callback=None) -> dict:
    """Processa CSV em lotes para evitar estouro de memória."""
    encodings = ['utf-8', 'latin1', 'iso-8859-1', 'cp1252']
    sep = None
    encoding = 'utf-8'

    for enc in encodings:
        try:
            with open(csv_path, "r", encoding=enc) as f:
                first_line = f.readline()
                sep = ";" if first_line.count(";") > first_line.count(",") else ","
                encoding = enc
                break
        except UnicodeDecodeError:
            continue

    if sep is None:
        raise ValueError("Não foi possível detectar o encoding do arquivo")

    with open(csv_path, "r", encoding=encoding) as f:
        total_lines = sum(1 for _ in f) - 1

    chunk_iterator = pd.read_csv(csv_path, dtype=str, sep=sep, encoding=encoding, chunksize=1000)

    expected_cols = ['Controle', "Nome do Colaborador", "Treinamento",
                    "Descricao Treinamento", "DataVencimento", "Status"]

    registros = []
    processed_lines = 0
    duplicates_count = 0

    for chunk in chunk_iterator:
        missing = [c for c in expected_cols if c not in chunk.columns]
        if missing:
            raise ValueError(f"Colunas faltando no CSV: {missing}")

        chunk = chunk[expected_cols].copy()

        def parse_date(x):
            if pd.isna(x) or not str(x).strip():
                return None
            try:
                num = float(x)
                return pd.to_datetime(num, unit="D", origin="1899-12-30").date()
            except:
                try:
                    return pd.to_datetime(x, dayfirst=True).date()
                except:
                    return None

        chunk["DataVencimento"] = chunk["DataVencimento"].apply(parse_date)

        before = len(chunk)
        chunk = chunk.drop_duplicates()
        after = len(chunk)
        duplicates_count += (before - after)

        for _, row in chunk.iterrows():
            registros.append({
                "codigo": str(row["Controle"]),
                "nome": str(row["Nome do Colaborador"]),
                "treinamento": str(row["Treinamento"]),
                "descricao": str(row["Descricao Treinamento"]),
                "data_vencimento": row["DataVencimento"].isoformat() if row["DataVencimento"] else None,
                "status": str(row["Status"])
            })

        processed_lines += len(chunk)
        if progress_callback:
            progress_callback(processed_lines, total_lines)

        del chunk
        gc.collect()

    return {
        "registros": registros,
        "total": len(registros),
        "duplicatas_eliminadas": duplicates_count
    }
