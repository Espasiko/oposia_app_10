import collections
import logging as lg
import os

import yaml
from langchain.chains import RetrievalQA
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
)
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams
from tavily import TavilyClient

# Importar nuestro cliente Ollama
from src.llm.ollama_client import OllamaClient


def initialize_logging():
    logger = lg.getLogger()
    logger.info("Initializing logging")
    logger.handlers = []
    handler = lg.StreamHandler()
    formatter = lg.Formatter("[%(asctime)s] [%(process)d] [%(levelname)s] [%(name)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(lg.INFO)
    logger.info("Initialized logging")
    lg.getLogger("uvicorn.error").handlers = logger.handlers


def initialize_app():
    """Inicializa la aplicación"""
    logger = lg.getLogger(initialize_app.__name__)
    logger.info("Inicializando aplicación")
    config_loader = _init_config()
    vector_store = _init_vector_store(config_loader)
    
    # Inicializar cliente Ollama
    ollama_client = _init_ollama_client(config_loader)
    
    # Inicializar cliente Tavily si es necesario
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    tavily_client = TavilyClient(api_key=tavily_api_key) if tavily_api_key else None
    
    logger.info("Aplicación inicializada")
    
    # Crear objeto con todas las dependencias inicializadas
    init_objects = collections.namedtuple(
        "init_objects", ["config_loader", "vector_store", "llm_client", "tavily_client"]
    )
    
    return init_objects(config_loader, vector_store, ollama_client, tavily_client)


def _init_config():
    yaml_config_path = os.path.join(os.environ["APP_PATH"], "config", "config.yaml")
    with open(yaml_config_path, "r") as stream:
        config_loader = yaml.safe_load(stream)
    return config_loader


def _init_vector_store(config_loader):
    logger = lg.getLogger(_init_vector_store.__name__)
    logger.info("Initializing vector store")
    if config_loader["vector_store"] == "qdrant":
        vector_store = _init_vector_stores_qdrant(config_loader)
    else:
        raise ValueError("Vector Database not configured")
    return vector_store


def _init_vector_stores_qdrant(config_loader):
    logger = lg.getLogger(_init_vector_stores_qdrant.__name__)
    logger.info("Initializing vector stores")
    
    # Configuración simplificada sin autenticación
    qdrant_client = QdrantClient(
        url="http://localhost:6333",
        prefer_grpc=False,  # Usar HTTP en lugar de gRPC
        timeout=60.0
    )
    
    # Configurar embeddings
    embeddings = HuggingFaceEmbeddings(
        model_name=config_loader["embeddings_model_name"],
        model_kwargs={"device": "cpu"},
    )
    
    vector_stores = {}
    collection_name = "justicio"  # Usar un nombre de colección fijo para simplificar
    
    try:
        # Verificar si la colección existe
        collections = qdrant_client.get_collections()
        collection_names = [col.name for col in collections.collections]
        
        if collection_name not in collection_names:
            logger.info(f"Creating collection '{collection_name}' for vector store")
            qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=config_loader.get("embeddings_model_size", 768), 
                    distance=config_loader.get("distance_type", "Cosine")
                ),
                on_disk_payload=True,
            )
            logger.info("Created collection [%s] for vector store", collection_name)
        
        # Inicializar el vector store
        vector_store = Qdrant(
            client=qdrant_client,
            collection_name=collection_name,
            embeddings=embeddings
        )
        
        vector_stores[collection_name] = vector_store
        logger.info("Initialized vector store for collection [%s]", collection_name)
        
    except Exception as e:
        logger.error(f"Error initializing Qdrant vector store: {str(e)}")
        raise
    
    return vector_stores


def _init_ollama_client(config_loader: dict) -> OllamaClient:
    """Inicializa el cliente de Ollama.
    
    Args:
        config_loader: Configuración de la aplicación
        
    Returns:
        Instancia de OllamaClient
    """
    logger = lg.getLogger(_init_ollama_client.__name__)
    logger.info("🔌 Inicializando cliente de Ollama...")
    
    # Crear el cliente con la configuración
    client = OllamaClient(config=config_loader)
    
    logger.info(f"✅ Cliente de Ollama inicializado con el modelo: {client.config.get('model', 'tinyllama')}")
    return client


def _init_openai_client():
    """Función obsoleta, mantenida por compatibilidad."""
    logger = lg.getLogger(_init_openai_client.__name__)
    logger.warning("Esta función está obsoleta. Usa OllamaClient en su lugar.")
    return None


def _exists_collection(qdrant_client, collection_name):
    """Verifica si una colección existe en Qdrant.
    
    Args:
        qdrant_client: Cliente de Qdrant
        collection_name: Nombre de la colección a verificar
        
    Returns:
        bool: True si la colección existe, False en caso contrario
    """
    logger = lg.getLogger(_exists_collection.__name__)
    try:
        collections = qdrant_client.get_collections()
        return any(collection.name == collection_name for collection in collections.collections)
    except Exception as e:
        logger.warning(f"Error al verificar la colección {collection_name}: {str(e)}")
        return False


def _init_retrieval_qa_llm(vector_store, config_loader, llm_client):
    """Inicializa el sistema de preguntas y respuestas con recuperación.
    
    Args:
        vector_store: Almacén vectorial para recuperación de documentos
        config_loader: Configuración de la aplicación
        llm_client: Cliente del modelo de lenguaje (Ollama)
        
    Returns:
        Objeto RetrievalQA configurado
    """
    logger = lg.getLogger(_init_retrieval_llm.__name__)
    logger.info("Inicializando sistema de preguntas y respuestas")
    
    # Configurar el recuperador de documentos
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": config_loader.get("top_k_results", 3)}
    )
    
    # Plantilla del sistema para el prompt
    system_template = (
        "Eres un asistente útil que responde preguntas sobre el BOE. "
        "Utiliza el siguiente contexto para responder la pregunta. "
        "Si no sabes la respuesta, simplemente di que no lo sabes.\n\n"
        "Contexto:\n{context}\n\n"
        "Pregunta: {question}\n"
        "Respuesta:"
    )
    
    # Configurar el prompt
    messages = [
        SystemMessagePromptTemplate.from_template(system_template)
    ]
    
    # Crear la cadena de recuperación
    retrieval_qa = RetrievalQA.from_chain_type(
        llm=llm_client.get_llm(),
        chain_type="stuff",
        return_source_documents=True,
        retriever=retriever,
        chain_type_kwargs={
            "prompt": ChatPromptTemplate.from_messages(messages),
            "verbose": True
        },
    )
    
    logger.info("Sistema de preguntas y respuestas inicializado")
    return retrieval_qa
