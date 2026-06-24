from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document

loader = PyPDFLoader("uploads/sample.pdf")
documents = loader.load()

text = "\n".join([doc.page_content for doc in documents])

sections = [
    "Attendance Rules",
    "Dress Code",
    "Library Rules",
    "Examination Rules",
    "Hostel Rules",
    "Placement Rules",
    "Anti-Ragging Policy",
    "Computer Lab Rules",
    "Conclusion"
]

docs = []

for i in range(len(sections)):
    start = text.find(sections[i])

    if i < len(sections) - 1:
        end = text.find(sections[i + 1])
        content = text[start:end]
    else:
        content = text[start:]

    docs.append(Document(page_content=content.strip()))

print("Documents Created:", len(docs))

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.from_documents(
    docs,
    embedding_model
)

db.save_local("faiss_db")

print("FAISS Database Created Successfully")