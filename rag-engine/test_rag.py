from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.load_local(
    "faiss_db",
    embedding_model,
    allow_dangerous_deserialization=True
)

query = input("Ask: ")

docs = db.similarity_search(query, k=1)

print("\nAnswer Found:\n")
print(docs[0].page_content)