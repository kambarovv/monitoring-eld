from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy import select
import os, sys

sys.path.insert(0, os.path.dirname(__file__) + "/../bot")
from database import AsyncSessionLocal, init_db, Company, Worker, Shift, AlertState, Settings, MessageTemplate
from config import SECRET_KEY, ADMIN_USERNAME, ADMIN_PASSWORD

app = FastAPI(title="ELD Bot Panel")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24h

# ─── Auth ─────────────────────────────────────────────────────────────────────

def create_token(data: dict):
    exp = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({**data, "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username != ADMIN_USERNAME:
            raise HTTPException(status_code=401)
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/api/auth/token")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    if form.username != ADMIN_USERNAME or form.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=400, detail="Wrong credentials")
    token = create_token({"sub": form.username})
    return {"access_token": token, "token_type": "bearer"}

# ─── Schemas ──────────────────────────────────────────────────────────────────

class CompanyIn(BaseModel):
    name: str
    company_key: str
    eld_provider: str = "factor"
    is_active: bool = True

class WorkerIn(BaseModel):
    name: str
    telegram_id: Optional[str] = None
    telegram_username: Optional[str] = None
    is_active: bool = True

class ShiftIn(BaseModel):
    worker_id: int
    shift_type: str
    day_of_week: int
    worker_id_2: Optional[int] = None

class SettingIn(BaseModel):
    value: str

# ─── Companies ────────────────────────────────────────────────────────────────

@app.get("/api/companies")
async def list_companies(user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(Company))
        return [_company_dict(c) for c in r.scalars().all()]

@app.post("/api/companies")
async def create_company(data: CompanyIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = Company(**data.dict())
        s.add(obj)
        await s.commit()
        await s.refresh(obj)
        return _company_dict(obj)

@app.put("/api/companies/{cid}")
async def update_company(cid: int, data: CompanyIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Company, cid)
        if not obj:
            raise HTTPException(404)
        for k, v in data.dict().items():
            setattr(obj, k, v)
        await s.commit()
        return _company_dict(obj)

@app.delete("/api/companies/{cid}")
async def delete_company(cid: int, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Company, cid)
        if obj:
            await s.delete(obj)
            await s.commit()
    return {"ok": True}

def _company_dict(c):
    return {"id": c.id, "name": c.name, "company_key": c.company_key,
            "eld_provider": c.eld_provider, "is_active": c.is_active}

# ─── Workers ──────────────────────────────────────────────────────────────────

@app.get("/api/workers")
async def list_workers(user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(Worker))
        return [_worker_dict(w) for w in r.scalars().all()]

@app.post("/api/workers")
async def create_worker(data: WorkerIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = Worker(**data.dict())
        s.add(obj)
        await s.commit()
        await s.refresh(obj)
        return _worker_dict(obj)

@app.put("/api/workers/{wid}")
async def update_worker(wid: int, data: WorkerIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Worker, wid)
        if not obj:
            raise HTTPException(404)
        for k, v in data.dict().items():
            setattr(obj, k, v)
        await s.commit()
        return _worker_dict(obj)

@app.delete("/api/workers/{wid}")
async def delete_worker(wid: int, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Worker, wid)
        if obj:
            await s.delete(obj)
            await s.commit()
    return {"ok": True}

def _worker_dict(w):
    return {"id": w.id, "name": w.name, "telegram_id": w.telegram_id,
            "telegram_username": w.telegram_username, "is_active": w.is_active}

# ─── Shifts / Timetable ───────────────────────────────────────────────────────

@app.get("/api/shifts")
async def list_shifts(user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(Shift))
        return [_shift_dict(sh) for sh in r.scalars().all()]

@app.post("/api/shifts")
async def create_shift(data: ShiftIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = Shift(**data.dict())
        s.add(obj)
        await s.commit()
        await s.refresh(obj)
        return _shift_dict(obj)

@app.put("/api/shifts/{sid}")
async def update_shift(sid: int, data: ShiftIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Shift, sid)
        if not obj:
            raise HTTPException(404)
        for k, v in data.dict().items():
            setattr(obj, k, v)
        await s.commit()
        return _shift_dict(obj)

@app.delete("/api/shifts/{sid}")
async def delete_shift(sid: int, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Shift, sid)
        if obj:
            await s.delete(obj)
            await s.commit()
    return {"ok": True}

def _shift_dict(sh):
    return {"id": sh.id, "worker_id": sh.worker_id, "shift_type": sh.shift_type,
            "day_of_week": sh.day_of_week, "worker_id_2": sh.worker_id_2}

# ─── Settings ─────────────────────────────────────────────────────────────────

@app.get("/api/settings")
async def get_settings(user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(Settings))
        return {obj.key: obj.value for obj in r.scalars().all()}

@app.put("/api/settings/{key}")
async def update_setting(key: str, data: SettingIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        obj = await s.get(Settings, key)
        if obj:
            obj.value = data.value
        else:
            s.add(Settings(key=key, value=data.value))
        await s.commit()
    return {"key": key, "value": data.value}

# ─── Alert history ────────────────────────────────────────────────────────────

@app.get("/api/alerts")
async def list_alerts(user=Depends(get_current_user), limit: int = 100):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(AlertState).order_by(AlertState.created_at.desc()).limit(limit))
        return [_alert_dict(a) for a in r.scalars().all()]

def _alert_dict(a):
    return {
        "id": a.id, "driver_id": a.driver_id, "company_key": a.company_key,
        "alert_type": a.alert_type, "status_field": a.status_field,
        "is_fixed": a.is_fixed, "fixed_by_worker_id": a.fixed_by_worker_id,
        "first_sent_at": str(a.first_sent_at), "last_sent_at": str(a.last_sent_at),
    }

# ─── Templates ───────────────────────────────────────────────────────────────

class TemplateIn(BaseModel):
    label: str
    template: str
    is_active: bool = True

@app.get("/api/templates")
async def list_templates(user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        r = await s.execute(select(MessageTemplate).order_by(MessageTemplate.id))
        return [_template_dict(t) for t in r.scalars().all()]

@app.put("/api/templates/{tid}")
async def update_template(tid: int, data: TemplateIn, user=Depends(get_current_user)):
    async with AsyncSessionLocal() as s:
        t = await s.get(MessageTemplate, tid)
        if not t: raise HTTPException(404)
        t.label = data.label
        t.template = data.template
        t.is_active = data.is_active
        await s.commit()
        return _template_dict(t)

def _template_dict(t):
    return {"id": t.id, "name": t.name, "label": t.label, "template": t.template, "is_active": t.is_active}

# ─── Serve React frontend ─────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    import sys
    sys.path.insert(0, os.path.dirname(__file__) + "/../bot")
    await init_db()

frontend_path = os.path.join(os.path.dirname(__file__), "../web/dist")
if os.path.exists(frontend_path):
    app.mount("/assets", StaticFiles(directory=f"{frontend_path}/assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        index = os.path.join(frontend_path, "index.html")
        return FileResponse(index)
