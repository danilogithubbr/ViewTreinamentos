from models.database import buscar_treinamentos_sqlalchemy, obter_estatisticas

def buscar_treinamentos(codigo: str = None, nome: str = None, limite: int = 100) -> list:
    return buscar_treinamentos_sqlalchemy(codigo=codigo, nome=nome, limite=limite)

def estatisticas_banco() -> dict:
    return obter_estatisticas()
