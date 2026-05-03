# Holy Lyrics

Sistema web simples para igrejas: membros enviam hinos pelo celular,
admin visualiza no computador e exibe na tela de projeção (datashow).

Stack: **Python 3.11+ · FastAPI · SQLite · HTML/CSS/JS puro**.
Sem Node, sem React, sem Docker. Roda 100% no navegador.

---

## Estrutura

```
holy-lyrics/
└── backend/
    ├── main.py
    ├── database.py
    ├── server.py            # shim p/ supervisor (re-export de main:app)
    ├── requirements.txt
    ├── templates/
    │   ├── index.html       # /        formulário de envio (mobile)
    │   ├── admin.html       # /admin   painel de controle
    │   └── display.html     # /display tela de projeção
    └── static/
        └── style.css
```

---

## Páginas

| URL | Quem usa | O que faz |
|---|---|---|
| `/` | Membros (mobile) | Formulário com nome, título do hino e letra (opcional) |
| `/admin` | Operador (PC) | Lista de hinos recebidos em tempo real (polling 2.5s); botão **Exibir** |
| `/display` | Datashow | Tela cheia, fundo escuro, atualiza automaticamente (polling 2s). Pressione `F` para fullscreen |

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/submit` | Recebe `name`, `title`, `lyrics` (form-data). Cria hino |
| `GET`  | `/submissions` | Lista todos os hinos |
| `POST` | `/select` | `submission_id` → marca hino para o datashow |
| `GET`  | `/current` | Retorna o hino atual no datashow |
| `POST` | `/clear` | Limpa o datashow |
| `POST` | `/delete` | `submission_id` → apaga um hino |
| `GET`  | `/health` | Healthcheck |

---

## Rodar localmente (VS Code / qualquer PC)

### Pré-requisitos
- **Python 3.11 ou superior** (`python --version`)

### Passos

```bash
cd backend
python -m venv .venv

# Linux/Mac
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
uvicorn main:app --reload
```

App sobe em `http://localhost:8000`. Acesse:
- `http://localhost:8000/` — formulário
- `http://localhost:8000/admin` — painel
- `http://localhost:8000/display` — datashow

> O banco SQLite é criado automaticamente em `backend/holy_lyrics.db`.

### Usar em rede local da igreja

Para os membros enviarem do celular pela rede WiFi da igreja:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Descubra o IP do PC (ex: `192.168.0.10`) e os membros acessam:
`http://192.168.0.10:8000` no celular. 🙏

---

## Deploy no Render (gratuito)

1. Suba o projeto no GitHub
2. Crie um **Web Service** novo no [Render](https://render.com)
3. Configure:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Deploy! 🚀

> Render free tier "dorme" depois de 15 min sem uso. Para uso ininterrupto durante
> o culto, recomendamos usar localmente em rede WiFi (mais rápido e confiável).

---

## Tecnologias

- **FastAPI 0.110.1** — framework web async
- **Uvicorn 0.25.0** — servidor ASGI
- **Jinja2 3.1.6** — templates HTML
- **SQLite** (built-in do Python) — banco de dados zero-config
- **HTML/CSS/JS** — sem build step, sem framework

---

## Atalhos úteis

- Na tela de **Display**: pressione `F` para entrar/sair de fullscreen
- No **Admin**: o botão "Abrir Datashow" abre o display em popup nova janela
- Polling automático mantém tudo sincronizado (sem WebSocket — simples e funciona)

---

Que Deus abençoe o ministério! 🙌
