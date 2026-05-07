import os
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.trello.com/1"

_DAYS_PT = {
    0: "Segunda-feira",
    1: "Terça-feira",
    2: "Quarta-feira",
    3: "Quinta-feira",
    4: "Sexta-feira",
    5: "Sábado",
    6: "Domingo",
}

_STATUS_DISPLAY = {
    "a fazer": "A Fazer",
    "em andamento": "Em Andamento",
    "concluida": "Concluída",
    "concluída": "Concluída",
}


def _auth() -> dict:
    return {
        "key": os.getenv("TRELLO_API_KEY", ""),
        "token": os.getenv("TRELLO_TOKEN", ""),
    }


def _list_id_by_status(status: str) -> str | None:
    mapping = {
        "a fazer": os.getenv("TRELLO_LIST_A_FAZER_ID"),
        "em andamento": os.getenv("TRELLO_LIST_EM_ANDAMENTO_ID"),
        "concluida": os.getenv("TRELLO_LIST_CONCLUIDA_ID"),
        "concluída": os.getenv("TRELLO_LIST_CONCLUIDA_ID"),
    }
    return mapping.get(status.lower().strip())


def get_temporal_context() -> dict:
    """Retorna a data e hora atuais para contextualizar as tarefas do dia.

    Returns:
        dict com data, hora, dia da semana e ISO timestamp.
    """
    now = datetime.now(tz=ZoneInfo("America/Sao_Paulo"))
    return {
        "date": now.strftime("%d/%m/%Y"),
        "time": now.strftime("%H:%M"),
        "day_of_week": _DAYS_PT[now.weekday()],
        "iso": now.isoformat(),
    }


def create_trello_card(name: str, description: str) -> dict:
    """Cria um novo card na lista 'A Fazer' do Trello.

    Args:
        name: Nome/título da tarefa.
        description: Descrição detalhada da tarefa.

    Returns:
        dict com informações do card criado ou mensagem de erro.
    """
    list_id = os.getenv("TRELLO_LIST_A_FAZER_ID")
    if not list_id:
        return {
            "success": False,
            "error": """TRELLO_LIST_A_FAZER_ID não configurado no .env""",
        }

    params = {
        **_auth(),
        "idList": list_id,
        "name": name,
        "desc": description,
    }
    response = requests.post(f"{BASE_URL}/cards", params=params, timeout=10)

    if response.status_code == 200:
        card = response.json()
        return {
            "success": True,
            "card_id": card["id"],
            "card_name": card["name"],
            "card_url": card["shortUrl"],
            "status": "A Fazer",
        }
    return {"success": False, "error": response.text}


def list_trello_cards(status: str = "todos") -> dict:
    """Lista cards do Trello, com opção de filtrar por status.

    Args:
        status: 'todos', 'a fazer', 'em andamento' ou 'concluida'.

    Returns:
        dict com lista de cards e total encontrado.
    """
    status = status.lower().strip()

    if status == "todos":
        lists_to_query = [
            (os.getenv("TRELLO_LIST_A_FAZER_ID"), "A Fazer"),
            (os.getenv("TRELLO_LIST_EM_ANDAMENTO_ID"), "Em Andamento"),
            (os.getenv("TRELLO_LIST_CONCLUIDA_ID"), "Concluída"),
        ]
    else:
        list_id = _list_id_by_status(status)
        if not list_id:
            return {
                "success": False,
                "error": """
Status inválido: '{status}'.
Use: 'todos', 'a fazer', 'em andamento' ou 'concluida'.
""".strip().format(status=status),
            }
        lists_to_query = [
            (list_id, _STATUS_DISPLAY.get(status, status.title()))
        ]

    all_cards = []
    for list_id, status_name in lists_to_query:
        if not list_id:
            continue
        resp = requests.get(
            f"{BASE_URL}/lists/{list_id}/cards",
            params=_auth(),
            timeout=10,
        )
        if resp.status_code == 200:
            for card in resp.json():
                all_cards.append(
                    {
                        "card_id": card["id"],
                        "name": card["name"],
                        "description": card.get("desc", ""),
                        "status": status_name,
                        "url": card["shortUrl"],
                    }
                )

    return {"success": True, "total": len(all_cards), "cards": all_cards}


def update_card_status(card_id: str, new_status: str) -> dict:
    """Move um card para outra lista, alterando seu status.

    Args:
        card_id: ID do card no Trello.
        new_status: Novo status — 'a fazer', 'em andamento' ou 'concluida'.

    Returns:
        dict com resultado da operação.
    """
    list_id = _list_id_by_status(new_status)
    if not list_id:
        return {
            "success": False,
            "error": """
Status inválido: '{new_status}'.
Use: 'a fazer', 'em andamento' ou 'concluida'.
""".strip().format(new_status=new_status),
        }

    response = requests.put(
        f"{BASE_URL}/cards/{card_id}",
        params={**_auth(), "idList": list_id},
        timeout=10,
    )

    if response.status_code == 200:
        card = response.json()
        return {
            "success": True,
            "card_id": card["id"],
            "card_name": card["name"],
            "new_status": _STATUS_DISPLAY.get(
                new_status.lower().strip(), new_status
            ),
        }
    return {"success": False, "error": response.text}


def delete_trello_card(card_id: str) -> dict:
    """Remove permanentemente um card do Trello.

    Args:
        card_id: ID do card a ser removido.

    Returns:
        dict com resultado da operação.
    """
    response = requests.delete(
        f"{BASE_URL}/cards/{card_id}",
        params=_auth(),
        timeout=10,
    )
    if response.status_code == 200:
        return {
            "success": True,
            "message": f"""Card {card_id} removido com sucesso.""",
        }
    return {"success": False, "error": response.text}
