import datetime
from sqlalchemy import Column, String, Date, DateTime, Text, Integer
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Treinamento(Base):
    __tablename__ = "treinamentos"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    codigo = Column(String(100), nullable=False, index=True)
    nome = Column(String(255), nullable=False, index=True)
    treinamento = Column(String(255), nullable=False)
    descricao = Column(Text)
    data_vencimento = Column(Date)
    status = Column(String(100))
    data_importacao = Column(DateTime, default=datetime.datetime.now)

