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

Este projeto deve ser operado pelo Docker Compose oficial em [docker-compose.yml](/config/workspace/apps/barbearia/docker-compose.yml), com PostgreSQL e publicação pública via Traefik em `https://barbeiro.encontrei.cloud`.

### Subir ou reaplicar a aplicação oficial

```bash
cd /config/workspace/apps/barbearia
docker compose up -d --build --force-recreate barbearia_web
```

### Verificar logs do container web

```bash
docker logs --tail=120 barbearia_web
```

### Rodar comandos Django no container oficial

```bash
cd /config/workspace/apps/barbearia
docker compose exec barbearia_web python manage.py migrate --noinput
docker compose exec barbearia_web python manage.py seed_data
docker compose exec barbearia_web python manage.py benchmark_data
```

### Popular volume de testes no banco real

```bash
cd /config/workspace/apps/barbearia
docker compose exec barbearia_web python manage.py seed_data --sample-barbers 12 --customers 250 --days 30 --bookings-per-day 40
```

Opções úteis do seed:
- `--sample-barbers N`
- `--customers N`
- `--days N`
- `--bookings-per-day N`
- `--seed N`
- `--clear-bookings`
- `--clear-customers`

### Validar o site oficial

```bash
curl -k -I https://barbeiro.encontrei.cloud
```

Não use `runserver`, `.venv` dentro do projeto ou `:8000` no navegador para validar o ambiente oficial.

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

O ambiente oficial usa PostgreSQL no serviço `barbearia_db`, conectado ao app `barbearia_web` via Docker Compose. O SQLite local deve ser tratado apenas como artefato de desenvolvimento e não faz parte do fluxo de produção.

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
