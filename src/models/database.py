# models/database.py

import os
from pathlib import Path
import datetime
import gc
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .treinamento_model import Base, Treinamento

# Define o caminho do banco de dados
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{BASE_DIR}/storage/data/treinamentos.db"

# Configuração do banco
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_database():
    """Inicializa o banco de dados criando as tabelas."""
    Base.metadata.create_all(bind=engine)

def get_session():
    """Retorna uma sessão do banco de dados."""
    return SessionLocal()

def salvar_dados_sqlalchemy(registros):
    """Salva registros no banco de dados usando SQLAlchemy."""
    session = get_session()
    try:
        session.query(Treinamento).delete()
        
        batch_size = 1000
        for i in range(0, len(registros), batch_size):
            batch = registros[i:i + batch_size]
            objetos = [
                Treinamento(
                    codigo=reg["codigo"],
                    nome=reg["nome"],
                    treinamento=reg["treinamento"],
                    descricao=reg["descricao"],
                    data_vencimento=datetime.datetime.strptime(reg["data_vencimento"], "%Y-%m-%d").date() if reg["data_vencimento"] else None,
                    status=reg["status"]
                )
                for reg in batch
            ]
            session.bulk_save_objects(objetos)
            session.commit()
            gc.collect()
        
        return {
            "total_registros": len(registros),
            "data_importacao": datetime.datetime.now().isoformat(),
            "status": "sucesso"
        }
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

def buscar_treinamentos_sqlalchemy(codigo=None, nome=None, limite=100):
    """Busca treinamentos no banco de dados."""
    session = get_session()
    try:
        query = session.query(Treinamento)
        
        if codigo:
            query = query.filter(Treinamento.codigo.ilike(f"%{codigo}%"))
        if nome:
            query = query.filter(Treinamento.nome.ilike(f"%{nome}%"))
        
        resultados = query.limit(limite).all()
        
        return [
            {
                "codigo": r.codigo,
                "nome": r.nome,
                "treinamento": r.treinamento,
                "descricao": r.descricao,
                "data_vencimento": r.data_vencimento.isoformat() if r.data_vencimento else None,
                "status": r.status,
                "data_importacao": r.data_importacao.isoformat() if r.data_importacao else None
            }
            for r in resultados
        ]
    finally:
        session.close()

def obter_tamanho_banco():
    """Obtém o tamanho do arquivo do banco de dados."""
    if os.path.exists("treinamentos.db"):
        size = os.path.getsize("treinamentos.db")
        if size > 1024 * 1024:
            return f"{size / (1024 * 1024):.2f} MB"
        elif size > 1024:
            return f"{size / 1024:.2f} KB"
        else:
            return f"{size} bytes"
    return "Arquivo não encontrado"

def obter_estatisticas():
    """Obtém estatísticas do banco de dados."""
    session = get_session()
    try:
        total_registros = session.query(Treinamento).count()
        ultima_importacao = session.query(Treinamento.data_importacao)\
            .order_by(Treinamento.data_importacao.desc())\
            .first()
        
        return {
            "total_registros": total_registros,
            "ultima_importacao": ultima_importacao[0].isoformat() if ultima_importacao and ultima_importacao[0] else "Nunca",
            "tamanho_banco": obter_tamanho_banco()
        }
    finally:
        session.close()
