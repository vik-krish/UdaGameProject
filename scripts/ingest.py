from udaplay.rag.vector_store import VectorStoreManager
from udaplay.rag.ingest import ingest_folder

if __name__ == '__main__':
    store = VectorStoreManager()
    count = ingest_folder('data/games', store)
    print(f'Ingested {count} game(s) into ChromaDB.')
