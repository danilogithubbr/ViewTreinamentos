from models.database import salvar_dados_sqlalchemy
from utils.csv_utils import processar_csv_lotes

def importar_csv(csv_path: str, progress_callback=None) -> dict:
    resultado = processar_csv_lotes(csv_path, progress_callback)
    registros = resultado["registros"]
    resultado_db = salvar_dados_sqlalchemy(registros)
    return {
        **resultado,
        **resultado_db
    }
