import os
from datetime import datetime
from enum import Enum
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
DATABASE_TEST_URL = os.getenv("DATABASE_TEST_URL", "sqlite:///./test.db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class StatusAgendamento(str, Enum):
    agendado = "agendado"
    realizado = "realizado"
    cancelado = "cancelado"


class AgendamentoDB(Base):
    __tablename__ = "agendamentos"

    id = Column(Integer, primary_key=True, index=True)
    paciente = Column(String, index=True)
    medico = Column(String)
    data_hora = Column(DateTime)
    especialidade = Column(String)
    status = Column(SQLEnum(StatusAgendamento), default=StatusAgendamento.agendado)


Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class AgendamentoBase(BaseModel):
    paciente: str
    medico: str
    data_hora: datetime
    especialidade: str


class AgendamentoCreate(AgendamentoBase):
    pass


class AgendamentoUpdateStatus(BaseModel):
    status: StatusAgendamento


class AgendamentoResponse(AgendamentoBase):
    id: int
    status: StatusAgendamento

    model_config = {"from_attributes": True}


app = FastAPI()


@app.get("/agendamentos", response_model=List[AgendamentoResponse])
def ler_agendamentos(db: Session = Depends(get_db)):
    agendamentos = db.query(AgendamentoDB).all()
    return agendamentos


@app.post("/agendamentos", response_model=AgendamentoResponse, status_code=status.HTTP_201_CREATED)
def criar_agendamento(agendamento: AgendamentoCreate, db: Session = Depends(get_db)):
    db_agendamento = AgendamentoDB(**agendamento.model_dump())
    db.add(db_agendamento)
    db.commit()
    db.refresh(db_agendamento)
    return db_agendamento


@app.get("/agendamentos/{agendamento_id}", response_model=AgendamentoResponse)
def ler_agendamento(agendamento_id: int, db: Session = Depends(get_db)):
    agendamento = db.query(AgendamentoDB).filter(AgendamentoDB.id == agendamento_id).first()
    if agendamento is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agendamento não encontrado")
    return agendamento


@app.patch("/agendamentos/{agendamento_id}/status", response_model=AgendamentoResponse)
def atualizar_status_agendamento(agendamento_id: int, novo_status: AgendamentoUpdateStatus, db: Session = Depends(get_db)):
    agendamento = db.query(AgendamentoDB).filter(AgendamentoDB.id == agendamento_id).first()
    if agendamento is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agendamento não encontrado")
    
    agendamento.status = novo_status.status
    db.commit()
    db.refresh(agendamento)
    return agendamento


@app.delete("/agendamentos/{agendamento_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_agendamento(agendamento_id: int, db: Session = Depends(get_db)):
    agendamento = db.query(AgendamentoDB).filter(AgendamentoDB.id == agendamento_id).first()
    if agendamento is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agendamento não encontrado")
    
    db.delete(agendamento)
    db.commit()
    return
