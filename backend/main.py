"""
Holy Lyrics - FastAPI app
- Páginas: /, /admin, /display
- API: /submit, /submissions, /select, /current, /clear, /delete

Roda local com:  uvicorn main:app --reload
Deploy Render :  uvicorn main:app --host 0.0.0.0 --port $PORT
"""
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import database as db

ROOT = Path(__file__).parent
app = FastAPI(title="Holy Lyrics", version="1.0.0")

# CORS liberado (rede local da igreja)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static + templates
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")
templates = Jinja2Templates(directory=str(ROOT / "templates"))


@app.on_event("startup")
def _startup():
    db.init_db()


# ---------------------------------------------------------------- #
#  PÁGINAS HTML
# ---------------------------------------------------------------- #
def _ctx(request: Request, base: str = ""):
    return {"request": request, "base": base, "static": f"{base}/static"}


@app.get("/", response_class=HTMLResponse)
async def page_index(request: Request):
    return templates.TemplateResponse("index.html", _ctx(request))


@app.get("/admin", response_class=HTMLResponse)
async def page_admin(request: Request):
    return templates.TemplateResponse("admin.html", _ctx(request))


@app.get("/display", response_class=HTMLResponse)
async def page_display(request: Request):
    return templates.TemplateResponse("display.html", _ctx(request))


# ---------------------------------------------------------------- #
#  API
# ---------------------------------------------------------------- #
@app.post("/submit")
async def api_submit(
    name: str = Form(...),
    title: str = Form(...),
    lyrics: str = Form(""),
):
    name = (name or "").strip()
    title = (title or "").strip()
    if not name or not title:
        raise HTTPException(status_code=400, detail="Nome e título são obrigatórios")
    new_id = db.add_submission(name, title, lyrics)
    return {"ok": True, "id": new_id}


@app.get("/submissions")
async def api_submissions():
    return db.list_submissions()


@app.post("/select")
async def api_select(submission_id: int = Form(...)):
    item = db.get_submission(submission_id)
    if not item:
        raise HTTPException(status_code=404, detail="Hino não encontrado")
    db.set_current(submission_id)
    return {"ok": True, "current": item}


@app.get("/current")
async def api_current():
    cur = db.get_current()
    return cur or {}


@app.post("/clear")
async def api_clear():
    db.clear_current()
    return {"ok": True}


@app.post("/delete")
async def api_delete(submission_id: int = Form(...)):
    db.delete_submission(submission_id)
    return {"ok": True}


# ---------------------------------------------------------------- #
#  Healthcheck simples (Render / monitoramento)
# ---------------------------------------------------------------- #
@app.get("/health")
async def health():
    return {"status": "ok", "app": "Holy Lyrics"}


# ---------------------------------------------------------------- #
#  /api/* -> mesmas rotas (compatibilidade com proxy /api)
# ---------------------------------------------------------------- #
api_app = FastAPI()
api_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
api_app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static_api")
api_templates = Jinja2Templates(directory=str(ROOT / "templates"))


@api_app.get("/", response_class=HTMLResponse)
async def api_page_index(request: Request):
    return api_templates.TemplateResponse("index.html", _ctx(request, "/api"))


@api_app.get("/admin", response_class=HTMLResponse)
async def api_page_admin(request: Request):
    return api_templates.TemplateResponse("admin.html", _ctx(request, "/api"))


@api_app.get("/display", response_class=HTMLResponse)
async def api_page_display(request: Request):
    return api_templates.TemplateResponse("display.html", _ctx(request, "/api"))


@api_app.post("/submit")
async def api2_submit(name: str = Form(...), title: str = Form(...), lyrics: str = Form("")):
    return await api_submit(name, title, lyrics)


@api_app.get("/submissions")
async def api2_submissions():
    return await api_submissions()


@api_app.post("/select")
async def api2_select(submission_id: int = Form(...)):
    return await api_select(submission_id)


@api_app.get("/current")
async def api2_current():
    return await api_current()


@api_app.post("/clear")
async def api2_clear():
    return await api_clear()


@api_app.post("/delete")
async def api2_delete(submission_id: int = Form(...)):
    return await api_delete(submission_id)


@api_app.get("/health")
async def api2_health():
    return await health()


app.mount("/api", api_app)
