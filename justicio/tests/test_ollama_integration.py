import os
import sys
import logging as lg
from pathlib import Path

# Configurar la variable de entorno APP_PATH
app_path = str(Path(__file__).parent.parent)
os.environ["APP_PATH"] = app_path

# Añadir el directorio raíz al path para poder importar los módulos
sys.path.append(app_path)

# Configurar logging antes de importar otros módulos
lg.basicConfig(
    level=lg.INFO,
    format='[%(asctime)s] [%(process)d] [%(levelname)s] [%(name)s] %(message)s'
)
logger = lg.getLogger(__name__)

try:
    from src.initialize import initialize_app
    from src.llm.ollama_client import OllamaClient
except ImportError as e:
    logger.error(f"Error al importar módulos: {e}")
    raise

# Configuración de logging ya realizada al inicio del archivo

def test_ollama_connection():
    """Prueba la conexión con el servidor Ollama."""
    logger.info("🔍 Probando conexión con Ollama...")
    
    # Configuración básica
    model_name = os.getenv("MODEL_NAME", "tinyllama")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    try:
        # Inicializar el cliente
        client = OllamaClient(
            model_name=model_name,
            base_url=base_url,
            temperature=0.1
        )
        
        # Hacer una pregunta de prueba
        question = "¿Puedes explicarme brevemente qué es un BOE?"
        logger.info(f"🤖 Haciendo pregunta al modelo: {question}")
        
        response = client.generate(question)
        
        logger.info("✅ Respuesta del modelo:")
        print("-" * 50)
        print(response)
        print("-" * 50)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al conectar con Ollama: {str(e)}")
        return False

def test_full_integration():
    """Prueba la integración completa del sistema."""
    logger.info("🚀 Probando integración completa del sistema...")
    
    try:
        # Inicializar la aplicación
        logger.info("🔧 Inicializando la aplicación...")
        app_objects = initialize_app()
        
        # Obtener los objetos necesarios
        config_loader = app_objects.config_loader
        vector_store = next(iter(app_objects.vector_store.values()))  # Tomar el primer vector store
        llm_client = app_objects.llm_client
        
        logger.info("✅ Aplicación inicializada correctamente")
        
        # Hacer una pregunta de prueba
        question = "¿Qué es la Seguridad Social en España?"
        logger.info(f"🤖 Haciendo pregunta al sistema: {question}")
        
        # Configurar el recuperador
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": config_loader.get("top_k_results", 3)}
        )
        
        # Obtener documentos relevantes
        docs = retriever.get_relevant_documents(question)
        
        logger.info(f"📄 Documentos recuperados: {len(docs)}")
        for i, doc in enumerate(docs, 1):
            logger.info(f"  {i}. {doc.metadata.get('source', 'Sin fuente')} - Puntuación: {doc.metadata.get('score', 'N/A')}")
        
        # Generar respuesta
        logger.info("🧠 Generando respuesta...")
        response = llm_client.generate(f"Basándote en la siguiente pregunta: {question}\n\nContexto: {docs[0].page_content if docs else 'Sin contexto'}")
        
        logger.info("✅ Respuesta generada:")
        print("\n" + "="*80)
        print(f"Pregunta: {question}")
        print("-"*80)
        print(f"Respuesta: {response}")
        print("="*80 + "\n")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error en la prueba de integración: {str(e)}", exc_info=True)
        return False

if __name__ == "__main__":
    logger.info("🚀 Iniciando pruebas de integración con Ollama")
    
    # Prueba 1: Conexión con Ollama
    logger.info("\n" + "="*50)
    logger.info("PRUEBA 1: Conexión con Ollama")
    logger.info("="*50)
    connection_ok = test_ollama_connection()
    
    if connection_ok:
        logger.info("✅ Prueba de conexión exitosa")
        
        # Prueba 2: Integración completa
        logger.info("\n" + "="*50)
        logger.info("PRUEBA 2: Integración completa del sistema")
        logger.info("="*50)
        
        integration_ok = test_full_integration()
        
        if integration_ok:
            logger.info("✅ Prueba de integración completada con éxito")
        else:
            logger.error("❌ La prueba de integración ha fallado")
    else:
        logger.error("❌ No se pudo establecer conexión con Ollama. Verifica que el servicio esté en ejecución.")
        sys.exit(1)
