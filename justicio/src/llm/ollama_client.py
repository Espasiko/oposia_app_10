import os
import logging as lg
from typing import Optional, Dict, Any, Union
from langchain_community.llms import Ollama
import yaml

logger = lg.getLogger(__name__)

class OllamaClient:
    """Cliente para interactuar con modelos de Ollama."""
    
    def __init__(self, config: Optional[Union[Dict, str]] = None, **kwargs):
        """Inicializa el cliente de Ollama.
        
        Args:
            config: Configuración como diccionario o ruta al archivo YAML.
                   Si es None, se intentará cargar desde la ruta por defecto.
            **kwargs: Argumentos adicionales para el modelo que sobrescriben la configuración
        """
        # Cargar configuración
        self.config = self._load_config(config) if config is not None else {}
        
        # Configuración por defecto
        default_config = {
            'model': 'tinyllama',
            'base_url': 'http://localhost:11434',
            'temperature': 0.1,
            'top_p': 0.9,
            'top_k': 40,
            'num_ctx': 2048,
            'repeat_penalty': 1.1
        }
        
        # Combinar configuraciones (los argumentos tienen prioridad sobre el archivo de configuración)
        self.config = {**default_config, **self.config, **kwargs}
        
        # Inicializar el modelo
        self.llm = self._initialize_llm()
    
    def _load_config(self, config: Union[Dict, str]) -> Dict:
        """Carga la configuración desde un diccionario o archivo YAML."""
        if isinstance(config, dict):
            return config
            
        try:
            # Si es una ruta a un archivo YAML
            if isinstance(config, str) and os.path.isfile(config):
                with open(config, 'r') as f:
                    config_data = yaml.safe_load(f)
                    return config_data.get('ollama', {})
            
            # Si es una ruta relativa al directorio de configuración
            config_path = os.path.join(os.environ.get('APP_PATH', ''), 'config', 'config.yaml')
            if os.path.isfile(config_path):
                with open(config_path, 'r') as f:
                    config_data = yaml.safe_load(f)
                    return config_data.get('ollama', {})
                    
            return {}
            
        except Exception as e:
            logger.warning(f"No se pudo cargar la configuración: {e}")
            return {}
        
    def _initialize_llm(self) -> Ollama:
        """Inicializa el modelo de lenguaje con la configuración cargada."""
        logger.info(f"Inicializando modelo Ollama: {self.config['model']}")
        logger.debug(f"Configuración del modelo: {self.config}")
        
        # Extraer los parámetros específicos del modelo
        model_params = {
            'temperature': self.config.get('temperature', 0.1),
            'top_p': self.config.get('top_p', 0.9),
            'top_k': self.config.get('top_k', 40),
            'num_ctx': self.config.get('num_ctx', 2048),
            'repeat_penalty': self.config.get('repeat_penalty', 1.1),
        }
        
        # Inicializar el modelo con la configuración
        return Ollama(
            base_url=self.config.get('base_url', 'http://localhost:11434'),
            model=self.config.get('model', 'tinyllama'),
            **model_params
        )
    
    def get_llm(self) -> Ollama:
        """Obtiene la instancia del modelo de lenguaje."""
        return self.llm
    
    def generate(self, prompt: str, **kwargs) -> str:
        """Genera texto a partir de un prompt.
        
        Args:
            prompt: Texto de entrada para el modelo
            **kwargs: Argumentos adicionales para la generación que sobrescriben la configuración
            
        Returns:
            Texto generado por el modelo
        """
        try:
            # Combinar la configuración con los argumentos proporcionados
            generation_params = {
                'temperature': self.config.get('temperature', 0.1),
                'top_p': self.config.get('top_p', 0.9),
                'top_k': self.config.get('top_k', 40),
                'num_ctx': self.config.get('num_ctx', 2048),
                'repeat_penalty': self.config.get('repeat_penalty', 1.1),
            }
            
            # Sobrescribir con cualquier parámetro proporcionado
            generation_params.update(kwargs)
            
            logger.debug(f"Generando con parámetros: {generation_params}")
            response = self.llm(prompt, **generation_params)
            return response.strip()
        except Exception as e:
            logger.error(f"Error al generar texto: {str(e)}", exc_info=True)
            raise
    
    @classmethod
    def from_config(cls, config: Union[Dict, str] = None, **kwargs):
        """Crea una instancia del cliente a partir de un diccionario de configuración o archivo YAML.
        
        Args:
            config: Diccionario con la configuración o ruta al archivo YAML
            **kwargs: Argumentos adicionales que sobrescriben la configuración
            
        Returns:
            Instancia de OllamaClient
        """
        return cls(config=config, **kwargs)
