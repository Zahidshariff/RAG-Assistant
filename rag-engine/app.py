from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import mysql.connector
import requests
import shutil
import os

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# -------------------------------
# MYSQL CONNECTION
# -------------------------------

db_mysql = mysql.connector.connect(
    host="localhost",
    user="root",
    password="zahid*2023",
    database="rag_chat"
)

cursor = db_mysql.cursor()

print("MySQL Connected Successfully")

# -------------------------------
# EMBEDDINGS
# -------------------------------

print("Loading Embedding Model...")

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("Embedding Model Loaded")

db = None

# -------------------------------
# HOME
# -------------------------------

@app.route("/")
def home():
    return "Multi PDF RAG + Llama3 + MySQL Running"

# -------------------------------
# UPLOAD PDF
# -------------------------------

@app.route("/upload", methods=["POST"])
def upload():

    global db

    files = request.files.getlist("pdf")

    if len(files) == 0:
        return jsonify({
            "message": "No PDF selected"
        })

    all_docs = []

    for file in files:

        filepath = os.path.join(
            UPLOAD_FOLDER,
            file.filename
        )

        file.save(filepath)

        loader = PyPDFLoader(filepath)

        docs = loader.load()

        for doc in docs:
            doc.metadata["source"] = file.filename

        all_docs.extend(docs)

    print("Documents Loaded:", len(all_docs))

    db = FAISS.from_documents(
        all_docs,
        embedding_model
    )

    db.save_local("faiss_db")

    print("FAISS Database Created")

    return jsonify({
        "message": f"{len(files)} PDF(s) uploaded successfully"
    })

# -------------------------------
# ASK QUESTION
# -------------------------------

@app.route("/ask", methods=["POST"])
def ask():

    global db

    if db is None:
        return jsonify({
            "answer": "Please upload PDF files first."
        })

    data = request.get_json()

    question = data["question"]

    docs = db.similarity_search(
        question,
        k=3
    )

    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    source = docs[0].metadata.get(
        "source",
        "Unknown"
    )

    prompt = f"""
You are a helpful AI assistant.

Answer ONLY from the provided context.

If user asks summary,
summarize the context.

If answer not found say:
'I could not find that information in the uploaded documents.'

Context:
{context}

Question:
{question}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    answer = response.json()["response"]

    # ------------------------
    # SAVE CHAT TO MYSQL
    # ------------------------

    cursor.execute(
        """
        INSERT INTO chat_history
        (question, answer, source)
        VALUES (%s,%s,%s)
        """,
        (
            question,
            answer,
            source
        )
    )

    db_mysql.commit()

    return jsonify({
        "answer": answer,
        "source": source
    })

# -------------------------------
# GET CHAT HISTORY
# -------------------------------

@app.route("/history", methods=["GET"])
def history():

    cursor.execute("""
        SELECT question,
               answer,
               source,
               created_at
        FROM chat_history
        ORDER BY id DESC
        LIMIT 50
    """)

    rows = cursor.fetchall()

    history = []

    for row in rows:

        history.append({
            "question": row[0],
            "answer": row[1],
            "source": row[2],
            "time": str(row[3])
        })

    return jsonify(history)
# -------------------------------
# CLEAR HISTORY
# -------------------------------

@app.route("/clear_history", methods=["DELETE"])
def clear_history():

    global db

    print("Deleting PDFs...")

    # Clear MySQL history
    cursor.execute("DELETE FROM chat_history")
    db_mysql.commit()

    # Delete uploaded PDFs
    if os.path.exists(UPLOAD_FOLDER):

        for filename in os.listdir(UPLOAD_FOLDER):

            file_path = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print("Deleted:", filename)

            except Exception as e:
                print("Error:", e)

    # Delete FAISS DB
    if os.path.exists("faiss_db"):

        import shutil

        shutil.rmtree(
            "faiss_db",
            ignore_errors=True
        )

        print("FAISS DB Deleted")

    db = None

    return jsonify({
        "message":
        "History, PDFs and Vector Database Deleted Successfully"
    })
@app.route("/files", methods=["GET"])
def files():

    pdfs = []

    for file in os.listdir(UPLOAD_FOLDER):
        if file.endswith(".pdf"):
            pdfs.append(file)

    return jsonify(pdfs)
# -------------------------------
# RUN
# -------------------------------

if __name__ == "__main__":

    print("Starting Flask Server...")

    app.run(
        host="0.0.0.0",
        port=8000,
        debug=True
    )