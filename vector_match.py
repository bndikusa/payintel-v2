import pandas as pd
import chromadb

invoices = pd.read_csv("invoices.csv")
payments = pd.read_csv("payments.csv")

client = chromadb.PersistentClient(path="vector_db")
collection = client.get_or_create_collection("invoices")

collection.upsert(
    ids=invoices["invoice_id"].tolist(),
    documents=(invoices["customer"] + " " + invoices["description"]).tolist(),
    metadatas=[{"amount": a} for a in invoices["amount"]],
)

for i, row in payments.iterrows():
    result = collection.query(
        query_texts=[row["payer"] + " " + row["memo"]],
        n_results=1,
    )
    print(row["payment_id"], "->", result["ids"][0][0],
          "distance", round(result["distances"][0][0], 2))