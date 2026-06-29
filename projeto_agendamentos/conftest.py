import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import Base, get_db, app, AgendamentoDB, DATABASE_TEST_URL
from fastapi.testclient import TestClient
from datetime import datetime


SQLALCHEMY_DATABASE_URL = DATABASE_TEST_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(name="db_session")
def db_session_fixture():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="client")
def client_fixture(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(name="agendamento_existente")
def agendamento_existente_fixture(client):
    agendamento_data = {
        "paciente": "Paciente Teste Existente",
        "medico": "Medico Teste Existente",
        "data_hora": "2026-07-01T10:00:00",
        "especialidade": "Cardiologia"
    }
    response = client.post("/agendamentos", json=agendamento_data)
    assert response.status_code == 201
    return response.json()
