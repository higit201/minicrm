import os
import sqlite3
from contextlib import closing

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

DB = os.getenv("DB_PATH", "crm.db")
app = FastAPI(title="Mini CRM and Effort Tracker")


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con:
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        with con:
            cur = con.execute(sql, args)
            return [dict(r) for r in cur.fetchall()], cur.lastrowid


def init_db():
    query("""CREATE TABLE IF NOT EXISTS clients(
        id INTEGER PRIMARY KEY, name TEXT NOT NULL, industry TEXT NOT NULL)""")
    query("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY, client_id INTEGER NOT NULL REFERENCES clients(id),
        title TEXT NOT NULL, estimated REAL NOT NULL, actual REAL NOT NULL)""")


init_db()


class Client(BaseModel):
    name: str = Field(min_length=1)
    industry: str = Field(min_length=1)


class Task(BaseModel):
    client_id: int
    title: str = Field(min_length=1)
    estimated: float = Field(gt=0)
    actual: float = Field(ge=0)


@app.get("/")
def home():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))


@app.get("/clients")
def list_clients():
    return query("SELECT * FROM clients")[0]


@app.post("/clients", status_code=201)
def add_client(c: Client):
    _, new_id = query("INSERT INTO clients(name, industry) VALUES(?,?)", (c.name, c.industry))
    return {"id": new_id, **c.model_dump()}


@app.post("/tasks", status_code=201)
def add_task(t: Task):
    try:
        _, new_id = query(
            "INSERT INTO tasks(client_id, title, estimated, actual) VALUES(?,?,?,?)",
            (t.client_id, t.title, t.estimated, t.actual))
    except sqlite3.IntegrityError:
        raise HTTPException(404, "Client not found")
    return {"id": new_id, **t.model_dump()}


def control_chart(values):
    """Individuals chart: mean +/- 2.66 * average moving range."""
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    mr = sum(abs(b - a) for a, b in zip(values, values[1:])) / (len(values) - 1)
    return {"mean": mean, "ucl": mean + 2.66 * mr, "lcl": mean - 2.66 * mr}


@app.get("/analytics")
def analytics():
    rows = query("""SELECT tasks.*, clients.name AS client FROM tasks
                    JOIN clients ON clients.id = tasks.client_id ORDER BY tasks.id""")[0]
    for r in rows:
        r["variance"] = (r["actual"] - r["estimated"]) / r["estimated"] * 100
    limits = control_chart([r["variance"] for r in rows])
    for r in rows:
        r["outlier"] = bool(limits) and not limits["lcl"] <= r["variance"] <= limits["ucl"]
    return {"limits": limits, "tasks": rows}
