import pytest
from datetime import datetime

def test_listar_agendamentos_vazio(client):
    response = client.get("/agendamentos")
    assert response.status_code == 200
    assert response.json() == []

def test_criar_agendamento(client):
    agendamento_data = {
        "paciente": "Paciente Teste",
        "medico": "Medico Teste",
        "data_hora": "2026-07-01T10:00:00",
        "especialidade": "Cardiologia"
    }
    response = client.post("/agendamentos", json=agendamento_data)
    assert response.status_code == 201
    assert response.json()["paciente"] == "Paciente Teste"
    assert response.json()["status"] == "agendado"
    assert "id" in response.json()

def test_verificar_persistenc_e_listagem(client):
    agendamento_data_1 = {
        "paciente": "Paciente Persistencia 1",
        "medico": "Medico Persistencia 1",
        "data_hora": "2026-07-02T11:00:00",
        "especialidade": "Dermatologia"
    }
    client.post("/agendamentos", json=agendamento_data_1)

    agendamento_data_2 = {
        "paciente": "Paciente Persistencia 2",
        "medico": "Medico Persistencia 2",
        "data_hora": "2026-07-03T12:00:00",
        "especialidade": "Oftalmologia"
    }
    client.post("/agendamentos", json=agendamento_data_2)

    response = client.get("/agendamentos")
    assert response.status_code == 200
    assert len(response.json()) == 2
    pacientes = [a["paciente"] for a in response.json()]
    assert "Paciente Persistencia 1" in pacientes
    assert "Paciente Persistencia 2" in pacientes

def test_buscar_agendamento_por_id(client):
    agendamento_data = {
        "paciente": "Paciente Busca",
        "medico": "Medico Busca",
        "data_hora": "2026-07-04T13:00:00",
        "especialidade": "Pediatria"
    }
    post_response = client.post("/agendamentos", json=agendamento_data)
    agendamento_id = post_response.json()["id"]

    get_response = client.get(f"/agendamentos/{agendamento_id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == agendamento_id
    assert get_response.json()["paciente"] == "Paciente Busca"

def test_buscar_agendamento_inexistente(client):
    response = client.get("/agendamentos/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

def test_atualizar_status_para_realizado(client):
    agendamento_data = {
        "paciente": "Paciente Status",
        "medico": "Medico Status",
        "data_hora": "2026-07-05T14:00:00",
        "especialidade": "Ginecologia"
    }
    post_response = client.post("/agendamentos", json=agendamento_data)
    agendamento_id = post_response.json()["id"]

    status_data = {"status": "realizado"}
    patch_response = client.patch(f"/agendamentos/{agendamento_id}/status", json=status_data)
    assert patch_response.status_code == 200
    assert patch_response.json()["id"] == agendamento_id
    assert patch_response.json()["status"] == "realizado"

def test_atualizar_status_agendamento_inexistente(client):
    status_data = {"status": "cancelado"}
    response = client.patch("/agendamentos/999/status", json=status_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

@pytest.mark.parametrize("invalid_status", ["pendente", "concluido", "qualquer_coisa"])
def test_atualizar_status_invalido(client, invalid_status):
    agendamento_data = {
        "paciente": "Paciente Invalido",
        "medico": "Medico Invalido",
        "data_hora": "2026-07-06T15:00:00",
        "especialidade": "Ortopedia"
    }
    post_response = client.post("/agendamentos", json=agendamento_data)
    agendamento_id = post_response.json()["id"]

    status_data = {"status": invalid_status}
    patch_response = client.patch(f"/agendamentos/{agendamento_id}/status", json=status_data)
    assert patch_response.status_code == 422

def test_deletar_agendamento(client):
    agendamento_data = {
        "paciente": "Paciente Deletar",
        "medico": "Medico Deletar",
        "data_hora": "2026-07-07T16:00:00",
        "especialidade": "Neurologia"
    }
    post_response = client.post("/agendamentos", json=agendamento_data)
    agendamento_id = post_response.json()["id"]

    delete_response = client.delete(f"/agendamentos/{agendamento_id}")
    assert delete_response.status_code == 204

def test_confirmar_remocao(client):
    agendamento_data = {
        "paciente": "Paciente Confirmar Remocao",
        "medico": "Medico Confirmar Remocao",
        "data_hora": "2026-07-08T17:00:00",
        "especialidade": "Endocrinologia"
    }
    post_response = client.post("/agendamentos", json=agendamento_data)
    agendamento_id = post_response.json()["id"]

    client.delete(f"/agendamentos/{agendamento_id}")

    get_response = client.get(f"/agendamentos/{agendamento_id}")
    assert get_response.status_code == 404

def test_deletar_agendamento_inexistente(client):
    response = client.delete("/agendamentos/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Agendamento não encontrado"

def test_isolamento_entre_testes(client):
    response = client.get("/agendamentos")
    assert response.status_code == 200
    assert response.json() == []

    agendamento_data = {
        "paciente": "Paciente Isolamento",
        "medico": "Medico Isolamento",
        "data_hora": "2026-07-09T18:00:00",
        "especialidade": "Psiquiatria"
    }
    client.post("/agendamentos", json=agendamento_data)

    response = client.get("/agendamentos")
    assert len(response.json()) == 1
    assert response.json()[0]["paciente"] == "Paciente Isolamento"
