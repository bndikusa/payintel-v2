import os, sqlite3
import pandas as pd
from google import genai

gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

invoices = pd.read_csv("invoices.csv")
names = dict(zip(invoices["invoice_id"], invoices["customer"]))
names["INV006"] = "Blue Sky Florist"

conn = sqlite3.connect("payintel.db")
rows = conn.execute("SELECT DISTINCT * FROM matches").fetchall()
facts = "\n".join(
    f"{r[0]} matched {r[1]} ({names.get(r[1], 'unknown')}), paid {r[2]}, owed {r[3]}, needs review: {bool(r[5])}"
    for r in rows)

question = input("Ask PayIntel: ")
prompt = f"""Answer using only these payment records.
If the records don't say, reply that you don't know.
Records:
{facts}
Question: {question}"""

reply = gemini.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
print(reply.text)