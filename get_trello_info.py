"""
Script auxiliar para obter os IDs do seu board e listas do Trello.
Execute: python get_trello_info.py
Copie os IDs para o arquivo .env
"""

import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("TRELLO_API_KEY")
TOKEN = os.getenv("TRELLO_TOKEN")


def check_credentials():
    if not API_KEY or not TOKEN:
        print("ERRO: TRELLO_API_KEY ou TRELLO_TOKEN não encontrados no .env")
        print("Copie .env.example para .env e preencha as credenciais.")
        sys.exit(1)


def get_boards() -> list:
    resp = requests.get(
        "https://api.trello.com/1/members/me/boards",
        params={"key": API_KEY, "token": TOKEN, "fields": "name,id"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def get_lists(board_id: str) -> list:
    resp = requests.get(
        f"https://api.trello.com/1/boards/{board_id}/lists",
        params={"key": API_KEY, "token": TOKEN},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    check_credentials()

    print("\n=== Seus Boards no Trello ===\n")
    boards = get_boards()

    for board in boards:
        print(f"Board: {board['name']}")
        print(f"  TRELLO_BOARD_ID={board['id']}")
        try:
            lists = get_lists(board["id"])
            for lst in lists:
                print(f"  Lista: {lst['name']}")
                print(f"    ID: {lst['id']}")
        except Exception as e:
            print(f"  Erro ao buscar listas: {e}")
        print()

    print("─" * 50)
    print("Copie os IDs acima para o arquivo .env")
    print("Renomeie as variáveis conforme o status de cada lista:")
    print("  TRELLO_LIST_A_FAZER_ID=...")
    print("  TRELLO_LIST_EM_ANDAMENTO_ID=...")
    print("  TRELLO_LIST_CONCLUIDA_ID=...")
