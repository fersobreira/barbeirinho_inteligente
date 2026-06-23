# Barbearia Prime — Sistema de Agendamento

Sistema web completo para barbearia desenvolvido com Python/Django.

## Funcionalidades

- **Área pública**: Home com serviços, barbeiros, agendamento online
- **Painel do Barbeiro**: Agenda do dia, próximos agendamentos, controle de status
- **Painel Admin**: Dashboard, CRUD de barbeiros e serviços, todos os agendamentos
- **Chat IA**: Interface de chat com respostas simuladas (pronto para integração com LLM)
- **Agendamento sem conflito**: Validação completa no backend
- **Visual premium**: Tema escuro com dourado, responsivo mobile-first

---

## Como rodar

### 1. Clone ou baixe o projeto

```bash
cd c:\ambiente_python\barbearia
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Crie (ou edite) o arquivo `.env` na raiz do projeto:

```env
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
```

### 5. Execute as migrations

```bash
python manage.py migrate
```

### 6. Popule os dados iniciais

```bash
python manage.py seed_data
```

Isso cria:
- Barbearia "Barbearia Prime"
- 4 serviços (Corte, Barba, Corte+Barba, Sobrancelha)
- 3 barbeiros (João, Lucas, Fernando) com horários seg–sab
- Superusuário `admin`

### 7. Inicie o servidor

```bash
python manage.py runserver
```

Acesse: **http://127.0.0.1:8000/**

---

## Credenciais de acesso

| Usuário     | Senha      | Tipo        |
|-------------|------------|-------------|
| `admin`     | `admin123` | Admin geral |
| `joao`      | `barber123`| Barbeiro    |
| `lucas`     | `barber123`| Barbeiro    |
| `fernando`  | `barber123`| Barbeiro    |

---

## URLs principais

| URL | Descrição |
|-----|-----------|
| `/` | Home pública |
| `/agendar/` | Agendamento online |
| `/chat/` | Chat com IA |
| `/accounts/login/` | Login |
| `/painel/` | Redireciona para painel correto |
| `/painel/admin/` | Dashboard admin |
| `/painel/barbeiro/` | Dashboard barbeiro |
| `/admin/` | Django Admin |

---

## Estrutura do Projeto

```
barbearia/
├── config/          # Configurações Django (settings, urls, wsgi)
├── core/            # App principal: home pública, context processor
├── accounts/        # Login, logout
├── business/        # Configurações da barbearia
├── barbers/         # Cadastro de barbeiros
├── services/        # Cadastro de serviços
├── schedules/       # Horários de trabalho, bloqueios
│   └── services.py  # Lógica de disponibilidade (get_available_slots)
├── bookings/        # Agendamentos
├── dashboard/       # Painéis admin e barbeiro
├── chat_ai/         # Estrutura do chat IA
│   └── tools.py     # Funções internas para a IA
├── templates/       # Templates HTML organizados por app
├── static/          # CSS, JS
│   └── css/
│       ├── main.css       # Estilos globais (tema escuro premium)
│       └── dashboard.css  # Estilos do painel
├── .env             # Variáveis de ambiente (não versionar)
├── requirements.txt
└── manage.py
```

---

## Banco de Dados

**Desenvolvimento**: SQLite (padrão, sem configuração extra)

**Produção com PostgreSQL**: Instale `psycopg2-binary` e configure no `.env`:

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=barbearia_db
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_PORT=5432
```

```bash
pip install psycopg2-binary
```

---

## Integração com IA (futura)

O sistema está pronto para receber uma LLM real. Em `chat_ai/tools.py` estão as funções:

- `list_services()` — lista serviços ativos
- `list_barbers()` — lista barbeiros ativos
- `check_available_slots(service_id, barber_id, date)` — horários disponíveis
- `create_booking_from_chat(...)` — cria agendamento validado
- `cancel_booking_from_chat(booking_id, phone)` — cancela agendamento
- `get_business_info()` — dados da barbearia

Para integrar OpenAI, Ollama ou outro provedor:
1. Instale o SDK desejado
2. Substitua a função `simulate_ai_response()` por uma chamada real à LLM
3. Passe as funções de `tools.py` como "tools/functions" para a API
