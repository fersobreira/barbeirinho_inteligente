# Deploy na VPS da Hostinger

## O que foi preparado

- Container da aplicacao Django com `gunicorn`
- Arquivos estaticos servidos no modo de producao
- Persistencia para banco SQLite e uploads em volumes Docker
- Inicializacao automatica com `migrate` e `collectstatic`

## 1. Preparar a VPS

Instale Docker e Docker Compose plugin na VPS Ubuntu:

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

## 2. Enviar o projeto

Na VPS:

```bash
mkdir -p ~/apps/barbearia
cd ~/apps/barbearia
```

Envie os arquivos do projeto para essa pasta.

## 3. Configurar variaveis

Crie o `.env` com base no `.env.example`:

```env
SECRET_KEY=gere-uma-chave-forte
DEBUG=False
ALLOWED_HOSTS=seu-dominio.com,www.seu-dominio.com,IP_DA_VPS
CSRF_TRUSTED_ORIGINS=https://seu-dominio.com,https://www.seu-dominio.com

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=/app/data/db.sqlite3

SEED_DATA=false
GUNICORN_WORKERS=3
GUNICORN_TIMEOUT=120
```

Se quiser popular dados de exemplo somente no primeiro boot:

```env
SEED_DATA=true
```

Depois volte para `false`.

## 4. Subir a aplicacao

```bash
docker compose up -d --build
```

Para acompanhar:

```bash
docker compose logs -f
```

## 5. Publicar com dominio

No painel da Hostinger:

- Aponte o dominio para o IP da VPS
- Configure proxy reverso para a porta `8000`
- Ative HTTPS

Se usar Nginx na VPS, uma configuracao basica e:

```nginx
server {
    server_name seu-dominio.com www.seu-dominio.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 6. Comandos uteis

Atualizar aplicacao:

```bash
docker compose up -d --build
```

Abrir shell Django:

```bash
docker compose exec web python manage.py shell
```

Criar superusuario:

```bash
docker compose exec web python manage.py createsuperuser
```
