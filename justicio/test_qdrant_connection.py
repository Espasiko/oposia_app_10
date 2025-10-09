import os
from qdrant_client import QdrantClient

def test_qdrant_connection():
    print("🔍 Probando conexión con Qdrant...")
    try:
        client = QdrantClient(
            url="http://localhost:6333",
            prefer_grpc=False,
            timeout=60.0
        )
        
        # Intentar una operación simple
        collections = client.get_collections()
        print("✅ Conexión exitosa con Qdrant")
        print(f"Colecciones existentes: {[col.name for col in collections.collections]}")
        return True
    except Exception as e:
        print(f"❌ Error al conectar con Qdrant: {str(e)}")
        return False

if __name__ == "__main__":
    test_qdrant_connection()
