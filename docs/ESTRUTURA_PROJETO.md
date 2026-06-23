# Estrutura do Projeto

## Visão Geral

O projeto Django da barbearia está em `/config/workspace/apps/barbearia/app` e sobe no ambiente oficial pelo Docker Compose em `/config/workspace/apps/barbearia/docker-compose.yml`.

No ambiente publicado:
- serviço web: `barbearia_web`
- banco: `barbearia_db`
- proxy reverso/TLS: Traefik
- domínio público: `https://barbeiro.encontrei.cloud`

O fluxo correto de operação é sempre pelo container oficial. Evite `runserver`, `.venv` local dentro do projeto e validação por `:8000` no navegador.

## Papel de Cada Pasta

### `config`
Responsável pela configuração global do Django.

Arquivos principais:
- `settings.py`: apps instalados, banco, static/media, segurança e leitura de variáveis de ambiente.
- `urls.py`: raiz das rotas do projeto.
- `wsgi.py` e `asgi.py`: pontos de entrada da aplicação.

### `core`
App principal da área pública.

Responsabilidades:
- renderizar a home pública
- injetar configurações globais da barbearia via context processor
- concentrar comandos administrativos em `core/management/commands`

Arquivos principais:
- `views.py`: home pública
- `urls.py`: rota `/`
- `context_processors.py`: expõe `BusinessSettings` para templates

### `accounts`
Login e logout usando `django.contrib.auth.User`.

Responsabilidades:
- autenticação de admin e barbeiros
- redirecionamento para os painéis após login

### `business`
Configurações globais da barbearia.

Responsabilidades:
- nome da barbearia
- endereço, telefone, WhatsApp, Instagram
- horário de abertura e fechamento
- intervalo padrão dos agendamentos
- timezone padrão

### `barbers`
Cadastro e perfil dos barbeiros.

Responsabilidades:
- perfil público do barbeiro
- associação 1:1 com `User`
- ativação/desativação
- permissão para gerenciar a própria agenda

### `services`
Catálogo de serviços.

Responsabilidades:
- nome do serviço
- descrição
- preço
- duração em minutos
- ativação/desativação

### `schedules`
Regras de disponibilidade da agenda.

Responsabilidades:
- horários semanais de trabalho por barbeiro
- bloqueios pontuais por data
- lógica central de cálculo de horários disponíveis

### `bookings`
Agendamentos do sistema.

Responsabilidades:
- formulário público de agendamento
- confirmação de agendamento
- API de horários disponíveis
- edição/cancelamento pelo painel admin
- atualização de status pelo barbeiro

### `customers`
Cadastro administrativo de clientes.

Responsabilidades:
- manter base de clientes por telefone
- listar histórico de atendimentos
- sincronizar clientes já existentes em agendamentos

### `dashboard`
Painéis de operação.

Responsabilidades:
- painel do barbeiro
- painel administrativo
- CRUD de barbeiros
- CRUD de serviços
- gestão de agendamentos
- edição de configurações da barbearia

### `chat_ai`
Camada de chat e automação conversacional.

Responsabilidades:
- sessão de chat
- mensagens por sessão
- ferramentas para listar barbeiros/serviços
- consulta de disponibilidade
- criação/cancelamento assistido de agendamentos

### `templates`
Templates HTML organizados por app.

Grupos visíveis:
- `core/`: home pública
- `accounts/`: login
- `bookings/`: wizard e confirmação
- `customers/`: listagem, detalhe e formulário
- `dashboard/admin/`: telas administrativas
- `dashboard/barber/`: telas do barbeiro
- `chat_ai/`: interface de chat
- `base.html`: layout global

### `static`
Assets estáticos, principalmente CSS.

Estrutura observada:
- `static/css/main.css`: visual global e área pública

## Modelos Principais

### `business.models.BusinessSettings`
Modelo singleton com os dados centrais da operação.

Campos principais:
- `name`
- `logo`
- `address`
- `phone`
- `whatsapp`
- `instagram`
- `opening_time`
- `closing_time`
- `appointment_interval_minutes`
- `default_timezone`
- `active`

### `barbers.models.Barber`
Perfil do barbeiro vinculado a `User`.

Campos principais:
- `user` (OneToOne com `django.contrib.auth.models.User`)
- `public_name`
- `bio`
- `photo`
- `phone`
- `active`
- `can_manage_own_schedule`

### `services.models.Service`
Serviço oferecido pela barbearia.

Campos principais:
- `name`
- `description`
- `price`
- `duration_minutes`
- `active`

### `schedules.models.WorkingHour`
Agenda semanal do barbeiro.

Campos principais:
- `barber`
- `weekday`
- `start_time`
- `end_time`
- `break_start`
- `break_end`
- `active`

Restrição importante:
- `unique_together = ['barber', 'weekday']`

### `schedules.models.BlockedTime`
Bloqueio pontual por data/horário.

Campos principais:
- `barber`
- `date`
- `start_time`
- `end_time`
- `reason`
- `created_by`

### `bookings.models.Booking`
Agendamento central do sistema.

Campos principais:
- `customer_name`
- `customer_phone`
- `customer_email`
- `barber`
- `service`
- `date`
- `start_time`
- `end_time`
- `status`
- `notes`
- `source`
- `created_by`

Status observados:
- `pending`
- `confirmed`
- `cancelled`
- `completed`
- `no_show`

Origens observadas:
- `web`
- `admin`
- `barber`
- `ai_chat`
- `whatsapp`

### `customers.models.Customer`
Cadastro administrativo de clientes.

Campos principais:
- `name`
- `phone`
- `email`
- `birthday`
- `notes`

### `chat_ai.models.ChatSession`
Sessão de conversa do chat.

Campos principais:
- `customer_name`
- `customer_phone`
- `status`

### `chat_ai.models.ChatMessage`
Mensagem individual do chat.

Campos principais:
- `session`
- `role`
- `content`
- `intent`
- `metadata`

## Relações Entre Apps e Modelos

Resumo das relações principais:
- `User` 1:1 `Barber`
- `Barber` 1:N `WorkingHour`
- `Barber` 1:N `BlockedTime`
- `Barber` 1:N `Booking`
- `Service` 1:N `Booking`
- `Customer` se relaciona com `Booking` de forma lógica pelo telefone (`customer_phone`)
- `ChatSession` 1:N `ChatMessage`
- `BusinessSettings` é usado de forma global nos templates

## Views e Rotas Principais

### Área pública
- `/` → home pública
- `/agendar/` → fluxo público de agendamento
- `/agendamento/confirmado/<id>/` → confirmação
- `/api/horarios-disponiveis/` → API JSON de horários disponíveis
- `/chat/` → home do chat
- `/chat/enviar/` → envio de mensagem do chat
- `/login/` e `/logout/` → autenticação

### Painel do barbeiro
- `/painel/` → redirecionamento inteligente
- `/painel/barbeiro/` → painel principal
- `/painel/barbeiro/agenda/` → agenda semanal
- `/painel/barbeiro/bloqueios/` → criar/listar bloqueios
- `/painel/barbeiro/bloqueios/<id>/remover/` → remover bloqueio
- `/painel/barbeiro/agendamento/<id>/status/<status>/` → atualizar status de agendamento próprio

### Painel admin
- `/painel/admin/` → dashboard principal
- `/painel/admin/barbeiros/` → CRUD de barbeiros
- `/painel/admin/servicos/` → CRUD de serviços
- `/painel/admin/agendamentos/` → CRUD de agendamentos
- `/painel/admin/clientes/` → gestão de clientes
- `/painel/admin/configuracoes/` → edição da barbearia
- `/admin/` → Django admin padrão

## Fluxos Principais

### Fluxo de cadastro de barbeiros
1. Admin acessa o painel administrativo.
2. Cria um `User` para autenticação.
3. Cria o `Barber` associado ao usuário.
4. Define nome público, bio, telefone, status e permissão de agenda.
5. Normalmente o seed cria horários padrão de segunda a sábado.

### Fluxo de clientes
1. O cliente público agenda sem precisar existir previamente em `Customer`.
2. O agendamento salva `customer_name` e `customer_phone` diretamente em `Booking`.
3. O app `customers` sincroniza a base administrativa a partir desses dados quando necessário.
4. O histórico do cliente é recuperado pelo telefone.

### Fluxo de serviços
1. Admin cadastra ou edita serviços no painel.
2. Serviços ativos aparecem na home e no wizard público.
3. A duração do serviço alimenta o cálculo do horário final e da disponibilidade.

### Fluxo de horários
1. Cada barbeiro possui `WorkingHour` por dia da semana.
2. Bloqueios extras entram por `BlockedTime`.
3. A função `get_available_slots()` em `schedules/services.py` considera:
   - horário semanal
   - intervalo de almoço
   - bloqueios
   - agendamentos existentes não cancelados
   - duração do serviço
   - intervalo configurado em `BusinessSettings`

### Fluxo de agendamentos
1. Cliente escolhe serviço, barbeiro, data e horário em `/agendar/`.
2. O frontend consulta `/api/horarios-disponiveis/`.
3. O backend valida novamente a disponibilidade.
4. O sistema cria um `Booking` com origem `web`.
5. Admin e barbeiro podem atualizar status no painel.
6. Cancelamentos não removem fisicamente o histórico.

## Comandos Customizados em `core/management/commands`

### `seed_data`
Cria ou garante:
- `BusinessSettings`
- serviços padrão
- barbeiros padrão com usuários
- horários de trabalho padrão
- superusuário admin
- barbeiros extras de demonstração
- clientes de teste
- agendamentos distribuídos por vários dias

Parâmetros suportados:
- `--sample-barbers`
- `--customers`
- `--days`
- `--bookings-per-day`
- `--seed`
- `--clear-bookings`
- `--clear-customers`

Uso no container oficial:

```bash
cd /config/workspace/apps/barbearia
docker compose exec barbearia_web python manage.py seed_data --sample-barbers 12 --customers 250 --days 30 --bookings-per-day 40
```

### `benchmark_data`
Exibe métricas de volume da base, como:
- total de barbeiros
- total de serviços
- total de clientes
- total de agendamentos
- distribuição por status
- distribuição por origem
- top barbeiros por volume
- produtividade diária na janela analisada

Uso no container oficial:

```bash
cd /config/workspace/apps/barbearia
docker compose exec barbearia_web python manage.py benchmark_data
```

## Como Rodar Comandos Administrativos Pelo Docker

Subir ou reaplicar o site oficial:

```bash
cd /config/workspace/apps/barbearia
docker compose up -d --build --force-recreate barbearia_web
```

Ver logs da aplicação:

```bash
docker logs --tail=120 barbearia_web
```

Executar comandos Django no container real:

```bash
cd /config/workspace/apps/barbearia
docker compose exec barbearia_web python manage.py migrate --noinput
docker compose exec barbearia_web python manage.py seed_data
docker compose exec barbearia_web python manage.py benchmark_data
```

## Como Aplicar Alterações no Site Oficial

Fluxo recomendado:
1. Editar apenas o código em `/config/workspace/apps/barbearia/app`.
2. Não versionar `.env`, `db.sqlite3`, `.venv`, `media`, `staticfiles`, caches ou arquivos temporários.
3. Rebuildar somente o serviço web oficial:

```bash
cd /config/workspace/apps/barbearia
docker compose up -d --build --force-recreate barbearia_web
```

4. Confirmar que o container ficou `Up`:

```bash
docker ps --format '{{.Names}} {{.Status}}' | grep barbearia_web
```

5. Conferir logs:

```bash
docker logs --tail=120 barbearia_web
```

6. Validar o site público sem usar `:8000`:

```bash
curl -k -I https://barbeiro.encontrei.cloud
```

## Observações Operacionais

- O domínio público passa pelo Traefik com HTTPS.
- O banco oficial é PostgreSQL, não SQLite.
- O `entrypoint.sh` executa `migrate` e `collectstatic` antes de iniciar o Gunicorn.
- O Dockerfile copia a aplicação inteira para `/app` dentro do container.
- O serviço `barbearia_web` expõe internamente a porta `8000`, mas a validação pública deve ser feita pelo domínio HTTPS.
