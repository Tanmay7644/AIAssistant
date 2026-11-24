import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = os.getenv("EMBED_MODEL")

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)

def get_embedding(text):
    response = client.embeddings.create(
        model = EMBED_MODEL,
        input = text
    )

    return response.data[0].embedding

import chromadb

chroma = chromadb.PersistentClient(path="./chromaStorage")

zorvex_collection = chroma.get_or_create_collection(
    name = "zorvex_technology",
    configuration = {
        "hnsw" : {
            "space" : "cosine"
        }
    }
)

chunks = {
    "c0" : "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1" : "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2" : "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c3" : "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}

ids = chunks.keys()
documents = chunks.values()

embeddings = []

for s in documents:
    embedding = get_embedding(s)
    embeddings.append(embedding)


zorvex_collection.upsert(
    ids = ["c0","c1","c2","c3"],
    documents = [
        "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
        "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
        "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
        "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
    ],
    embeddings = embeddings
)


query = "When is the production deployment allowed ?"
query_embedding  = get_embedding(query)

result = zorvex_collection.query(
    query_embeddings = [query_embedding],
    n_results = 1
)

print(result["documents"][0])