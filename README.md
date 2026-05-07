# Agente Organizador de Tarefas — Trello + Google ADK

Agente conversacional que organiza suas tarefas diárias criando e gerenciando cards no Trello,
construído com o [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

## Funcionalidades

- Inicia a conversa perguntando as tarefas do dia (com data e hora atuais)
- Cria um card no Trello para cada tarefa informada
- Lista tarefas com filtro por status
- Move cards entre as listas (A Fazer → Em Andamento → Concluída)
- Remove cards com confirmação antes de deletar

## Estrutura do projeto

```
agente-organizador-tarefas/
├── agente_organizador/
│   ├── __init__.py       # Exporta root_agent para o ADK
│   ├── agent.py          # Definição do agente e instrução
│   └── tools.py          # Ferramentas: Trello API + contexto temporal
├── .env.example          # Template de variáveis de ambiente
├── get_trello_info.py    # Script auxiliar para obter IDs do Trello
└── requirements.txt
```

## Pré-requisitos

- Python 3.12+
- Conta no [Trello](https://trello.com) com API Key gerada
- Chave de API do Google (Gemini) obtida em [aistudio.google.com](https://aistudio.google.com/app/apikey)

## Configuração

**1. Clone o repositório e acesse a pasta:**
```bash
git clone https://github.com/thimazzaro/Agente-Organizador-Tarefas.git
cd Agente-Organizador-Tarefas
```

**2. Crie e ative o ambiente virtual:**
```bash
python -m venv .venv
# Windows
.venv\Scripts\Activate.ps1
# Linux/Mac
source .venv/bin/activate
```

**3. Instale as dependências:**
```bash
pip install -r requirements.txt
```

**4. Configure as variáveis de ambiente:**
```bash
copy .env.example .env   # Windows
cp .env.example .env     # Linux/Mac
```

Edite o `.env` com suas credenciais:

| Variável | Descrição |
|---|---|
| `TRELLO_API_KEY` | Chave da API do Trello |
| `TRELLO_TOKEN` | Token gerado na autorização do Trello |
| `TRELLO_BOARD_ID` | ID do board no Trello |
| `TRELLO_LIST_A_FAZER_ID` | ID da lista "A Fazer" |
| `TRELLO_LIST_EM_ANDAMENTO_ID` | ID da lista "Em Andamento" |
| `TRELLO_LIST_CONCLUIDA_ID` | ID da lista "Concluída" |
| `GOOGLE_API_KEY` | Chave da API do Google (Gemini) |

**5. Descubra os IDs do seu board e listas:**
```bash
python get_trello_info.py
```

## Como rodar

```bash
adk web
```

Acesse [http://127.0.0.1:8000](http://127.0.0.1:8000), selecione **organizador_tarefas_trello**
e o agente inicia automaticamente perguntando as tarefas do dia.

## Ferramentas do agente

| Ferramenta | Descrição |
|---|---|
| `get_temporal_context` | Retorna data e hora atuais em PT-BR |
| `create_trello_card` | Cria card na lista "A Fazer" |
| `list_trello_cards` | Lista cards com filtro por status |
| `update_card_status` | Move card entre listas |
| `delete_trello_card` | Remove card permanentemente |

## Gerando o token do Trello

Acesse a URL abaixo substituindo `SUA_API_KEY` pela sua chave:

```
https://trello.com/1/authorize?expiration=never&name=OrganizadorTarefas&scope=read,write&response_type=token&key=SUA_API_KEY
```

## Tecnologias

- [Google ADK](https://google.github.io/adk-docs/) — framework de agentes de IA
- [Gemini API](https://ai.google.dev/) — modelo de linguagem
- [Trello API](https://developer.atlassian.com/cloud/trello/) — gerenciamento de tarefas
