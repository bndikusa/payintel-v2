import os, json
from typing import TypedDict
import pandas as pd
import chromadb
from google import genai
from langgraph.graph import StateGraph, END

print("1. starting")
payments = pd.read_csv("payments.csv")
gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
db = chromadb.PersistentClient(path="vector_db")
collection = db.get_or_create_collection("invoices")

DISTANCE_LIMIT = 1.0

class State(TypedDict):
    invoices: list
    matches: list
    risks: list
    review: list

def intake_agent(state):
    print("2. intake started")
    email = """Hi, please invoice Blue Sky Florist for the wedding
    flowers. Total is three hundred twenty dollars. Thanks, Priya"""
    prompt = f"""Read this invoice email. Reply with only JSON,
    with the keys customer, description and amount (a number).
    Email: {email}"""
    reply = gemini.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    text = reply.text.strip().strip("`").replace("json", "", 1).strip()
    new = json.loads(text)
    new["invoice_id"] = "INV006"
    invoices = pd.read_csv("invoices.csv").to_dict("records")
    invoices.append(new)
    print("Intake read:", new)
    return {"invoices": invoices}

def matching_agent(state):
    inv = state["invoices"]
    collection.upsert(
        ids=[i["invoice_id"] for i in inv],
        documents=[i["customer"] + " " + i["description"] for i in inv],
        metadatas=[{"amount": float(i["amount"])} for i in inv],
    )
    matches = []
    for _, row in payments.iterrows():
        r = collection.query(query_texts=[row["payer"] + " " + row["memo"]], n_results=1)
        matches.append({
            "payment": row["payment_id"],
            "invoice": r["ids"][0][0],
            "paid": float(row["amount"]),
            "owed": r["metadatas"][0][0]["amount"],
            "distance": round(r["distances"][0][0], 2),
        })
    return {"matches": matches}

def risk_agent(state):
    risks = []
    for m in state["matches"]:
        if m["paid"] != m["owed"]:
            risks.append(m["payment"] + ": amount mismatch")
        if m["paid"] > 800:
            risks.append(m["payment"] + ": large amount")
    return {"risks": risks}

def guardrail(state):
    review = [m["payment"] + ": weak match, distance " + str(m["distance"])
              for m in state["matches"] if m["distance"] > DISTANCE_LIMIT]
    return {"review": review + state["risks"]}

graph = StateGraph(State)
graph.add_node("intake", intake_agent)
graph.add_node("matching", matching_agent)
graph.add_node("risk", risk_agent)
graph.add_node("guardrail", guardrail)
graph.set_entry_point("intake")
graph.add_edge("intake", "matching")
graph.add_edge("matching", "risk")
graph.add_edge("risk", "guardrail")
graph.add_edge("guardrail", END)
app = graph.compile()

result = app.invoke({"invoices": [], "matches": [], "risks": [], "review": []})
for m in result["matches"]:
    print(m["payment"], "->", m["invoice"], "distance", m["distance"])
print("Needs a human to check:")
for r in result["review"]:
    print("  ", r)
import sqlite3
conn = sqlite3.connect("payintel.db")
conn.execute("""CREATE TABLE IF NOT EXISTS matches
    (payment TEXT, invoice TEXT, paid REAL, owed REAL,
     distance REAL, needs_review INTEGER)""")
flagged = {r.split(":")[0] for r in result["review"]}
for m in result["matches"]:
    conn.execute("INSERT INTO matches VALUES (?,?,?,?,?,?)",
        (m["payment"], m["invoice"], m["paid"], m["owed"],
         m["distance"], int(m["payment"] in flagged)))
conn.commit()
print("Saved", len(result["matches"]), "rows to payintel.db")