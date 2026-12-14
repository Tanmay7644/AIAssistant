import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv
import json
import logging

logger = logging.getLogger(__name__)
  
load_dotenv()

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)

KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE");

def load_documents(folder = KB_FOLDER):
    documents = []

    for name in os.listdir(folder):
        if not name.endswith(".txt"):
            continue

        path = os.path.join(folder,name)

        with open(path,"r",encoding="utf-8") as f:
            documents.append({
                "source" : name,
                "text" : f.read()
            })


    return documents

def get_embedding(text):
    response = client.embeddings.create(
        model = os.getenv("EMBED_MODEL"),
        input = text
    )

    return response.data[0].embedding

def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
    return chunks

def cosine_similarity(A, B):
    dot_prod = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_prod / (norm_a * norm_b)

def get_chunks(doc):
    chunks = []
    chunk_id = 0

    for part in doc["text"].split("\n\n"):
        part = part.strip()
        if(part):
            chunks.append({
                "source" : doc["source"],
                "chunk_id" : chunk_id,
                "text" : part
            })
            chunk_id += 1

    return chunks

def create_chunks(documents):
    chunks  = []
    for doc in documents:
        chunks.extend(get_chunks(doc))
    return chunks

# Saving to vector database
def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE,"w",encoding="utf-8") as f:
        json.dump(chunks,f,indent=4)

# retrieving from database
def load_vector_store():
    with open(VECTOR_STORE_FILE,"r",encoding="utf-8") as f:
        return json.load(f)


def load_chunks():
    if os.path.exists(VECTOR_STORE_FILE):
        chunks = load_vector_store()
        logger.info(f"Loaded {len(chunks)} chunks from {VECTOR_STORE_FILE}")
    else:
        documents = load_documents(KB_FOLDER)
        chunks = create_chunks(documents)
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        logger.info(f"Created and embedded {len(chunks)} chunks and saved to {VECTOR_STORE_FILE}")

    return chunks

chunks = load_chunks()

def search(query,top_k=3):
    vector = get_embedding(query)
    result = []
    for chunk in chunks:
        score = cosine_similarity(vector,chunk["vector"])

        result.append({
            "score" : score,
            "source" : chunk["source"],
            "chunk_id" : chunk["chunk_id"],
            "text": chunk["text"],
        })

    result.sort(key=lambda rec:rec["score"],reverse=True)
    return result[:top_k]