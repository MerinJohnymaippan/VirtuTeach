import os
import pickle
from sentence_transformers import SentenceTransformer
import faiss
from pdf_loader import load_pdf_text

VECTOR_DIR = "vectorstore"
DATA_DIR = "data"

def ingest_all_pdfs():
    os.makedirs(VECTOR_DIR, exist_ok=True)

    all_text = ""

    # 🔥 Load ALL PDFs from data folder
    for file in os.listdir(DATA_DIR):
        if file.endswith(".pdf"):
            pdf_path = os.path.join(DATA_DIR, file)
            print(f"📄 Loading {file}")
            text = load_pdf_text(pdf_path)
            all_text += text + "\n"

    if not all_text.strip():
        raise ValueError("❌ No text found in PDFs")

    # Chunk text
    chunks = [all_text[i:i+500] for i in range(0, len(all_text), 500)]

    print(f"🔹 Total chunks created: {len(chunks)}")

    # Embeddings
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    embeddings = model.encode(chunks)

    # FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    # Save
    faiss.write_index(index, f"{VECTOR_DIR}/index.faiss")

    with open(f"{VECTOR_DIR}/chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)

    print("✅ Multi-PDF Vectorstore created successfully!")

if __name__ == "__main__":
    ingest_all_pdfs()