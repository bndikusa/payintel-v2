import sqlite3
import chromadb
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="PayIntel API")

db = chromadb.PersistentClient(path="vector_db")
collection = db.get_or_create_collection("invoices")

class Payment(BaseModel):
    payer: str
    memo: str
    amount: float

def read_rows(sql):
    conn = sqlite3.connect("payintel.db")
    rows = conn.execute(sql).fetchall()
    conn.close()
    return [{"payment": r[0], "invoice": r[1], "paid": r[2], "owed": r[3],
             "distance": r[4], "needs_review": bool(r[5])} for r in rows]

@app.get("/matches")
def all_matches():
    return read_rows("SELECT * FROM matches")

@app.get("/review")
def needs_review():
    return read_rows("SELECT * FROM matches WHERE needs_review = 1")

@app.post("/match")
def match_payment(p: Payment):
    r = collection.query(query_texts=[p.payer + " " + p.memo], n_results=1)
    owed = r["metadatas"][0][0]["amount"]
    distance = round(r["distances"][0][0], 2)
    reasons = []
    if distance > 1.0:
        reasons.append("weak match")
    if p.amount != owed:
        reasons.append("amount mismatch")
    if p.amount > 800:
        reasons.append("large amount")
    return {"invoice": r["ids"][0][0], "owed": owed, "distance": distance,
            "needs_review": len(reasons) > 0, "reasons": reasons}