import os
import argparse
from langchain_community.embeddings import FakeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.cache import SQLiteCache
from settings import settings
from utils_pdf import process_pdf

# Simple text splitter fallback
class SimpleTextSplitter:
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def split_text(self, text):
        chunks = []
        for i in range(0, len(text), self.chunk_size - self.chunk_overlap):
            chunks.append(text[i:i + self.chunk_size])
        return chunks
    
    def split_documents(self, docs):
        results = []
        for doc in docs:
            text_chunks = self.split_text(doc.get('page_content', ''))
            for chunk in text_chunks:
                results.append({
                    'page_content': chunk,
                    'metadata': doc.get('metadata', {})
                })
        return results
    
    def create_documents(self, texts, metadatas=None):
        """Create documents from texts and metadatas."""
        docs = []
        for i, text in enumerate(texts):
            metadata = metadatas[i] if metadatas else {}
            chunks = self.split_text(text)
            for j, chunk in enumerate(chunks):
                doc_metadata = metadata.copy()
                doc_metadata['chunk'] = j
                docs.append({
                    'page_content': chunk,
                    'metadata': doc_metadata
                })
        return docs

RecursiveCharacterTextSplitter = SimpleTextSplitter

def ingest_pdfs(rebuild=False):
    pdf_dir = settings.PDF_DIR
    vector_dir = settings.VECTOR_DIR
    if rebuild or not os.path.exists(os.path.join(vector_dir, 'index.faiss')):
        all_blocks = []
        num_pdfs = 0
        num_blocks = 0
        num_tables = 0
        num_ocr = 0
        for pdf_file in os.listdir(pdf_dir):
            if pdf_file.endswith('.pdf'):
                num_pdfs += 1
                pdf_path = os.path.join(pdf_dir, pdf_file)
                blocks = process_pdf(pdf_path)
                for block in blocks:
                    all_blocks.append({
                        'page_content': block['page_content'],
                        'metadata': {
                            'source': pdf_file,
                            'page': block['page'],
                            'block_type': block['type'],
                            'chunk_id': len(all_blocks)
                        }
                    })
                    num_blocks += 1
                    if block['type'] == 'table':
                        num_tables += 1
                    elif block['type'] == 'ocr':
                        num_ocr += 1
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
        docs = text_splitter.create_documents(
            [b['page_content'] for b in all_blocks],
            [b['metadata'] for b in all_blocks]
        )
        embeddings = FakeEmbeddings(size=384)
        vectorstore = FAISS.from_documents(docs, embeddings)
        vectorstore.save_local(vector_dir)
        print(f"Ingested {num_pdfs} PDFs, {num_blocks} blocks ({num_tables} tables, {num_ocr} OCR), {len(docs)} chunks")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--rebuild', action='store_true')
    args = parser.parse_args()
    ingest_pdfs(args.rebuild)