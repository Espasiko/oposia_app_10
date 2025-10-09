# 🎓 OPOSIA - Plataforma Integral de Preparación para Oposiciones con IA

> **Repositorio limpio y listo para producción** | **BMAD Framework integrado** | **Sistema RAG con Qdrant**

## 📋 Tabla de Contenidos
- [Descripción General](#-descripción-general)
- [Arquitectura del Proyecto](#-arquitectura-del-proyecto)
- [Instalación Rápida](#-instalación-rápida)
- [Configuración Detallada](#-configuración-detallada)
- [Uso del Sistema](#-uso-del-sistema)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Tecnologías](#-tecnologías)
- [Contribución](#-contribución)

---

## 🌟 Descripción General

**OPOSIA** es una plataforma completa de preparación para oposiciones que combina:
- 🎯 **Frontend moderno** con Next.js 15 y TypeScript
- 🤖 **Sistema RAG (Retrieval-Augmented Generation)** para respuestas precisas sobre legislación
- 📚 **Base de datos vectorial** (Qdrant) con documentos del BOE
- 🧠 **BMAD Framework** para desarrollo asistido por IA
- 📊 **APIs especializadas** para scraping y análisis de documentos oficiales

### Características Principales
- ✅ Generación automática de tests con IA
- ✅ Mapas mentales inteligentes
- ✅ Búsqueda semántica en legislación española
- ✅ Sistema de autenticación con PocketBase
- ✅ Comunidad de estudiantes
- ✅ Seguimiento de progreso
- ✅ Agentes BMAD para desarrollo colaborativo

---

## 🏗️ Arquitectura del Proyecto

```
oposia_app_10/
├── app/                    # Frontend Next.js (páginas y API routes)
├── components/             # Componentes React reutilizables
├── lib/                    # Utilidades y servicios
├── justicio/              # Backend Python con FastAPI + RAG
│   ├── src/
│   │   ├── service/       # API REST
│   │   ├── llm/           # Cliente Ollama
│   │   ├── etls/          # ETL para BOE, BOA, etc.
│   │   └── initialize.py  # Inicialización de servicios
│   └── requirements.txt
├── BOE_API/               # API Django para scraping BOE
├── bmad/                  # Configuración BMAD
│   └── bmm/
│       ├── agents/        # Agentes especializados
│       ├── tasks/         # Tareas definidas
│       ├── workflows/     # Flujos de trabajo
│       └── config.yaml    # Configuración del proyecto
├── BMAD-METHOD/           # Framework BMAD core
├── bmad-method/           # Módulos BMAD adicionales
└── .env.example           # Plantilla de variables de entorno
```

---

## ⚡ Instalación Rápida

### Requisitos Previos
- **Node.js** 20+ y **pnpm** (o npm)
- **Python** 3.12+
- **Git**
- **Ollama** (para LLM local) - opcional
- **Qdrant** (para vector store) - opcional

### 1. Clonar el Repositorio
```bash
git clone https://github.com/Espasiko/oposia_app_10.git
cd oposia_app_10
```

### 2. Instalar Dependencias del Frontend
```bash
# Instalar pnpm si no lo tienes
npm install -g pnpm

# Instalar dependencias
pnpm install
```

### 3. Instalar Dependencias del Backend Python
```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias de justicio
pip install -r justicio/requirements.txt

# (Opcional) Instalar dependencias de BOE_API
pip install -r BOE_API/requirements.txt
```

### 4. Configurar Variables de Entorno
```bash
# Copiar plantilla
cp .env.example .env

# Editar .env con tus credenciales
nano .env
```

### 5. Iniciar Servicios

#### Frontend (Next.js)
```bash
pnpm dev
# Acceder a http://localhost:3000
```

#### Backend RAG (Justicio)
```bash
cd justicio
source ../venv/bin/activate
uvicorn src.service.main:APP --reload --host 0.0.0.0 --port 8000
# API disponible en http://localhost:8000
```

#### Ollama (LLM local) - Opcional
```bash
# Instalar Ollama: https://ollama.ai
ollama serve
ollama pull tinyllama  # o el modelo que prefieras
```

#### Qdrant (Vector Store) - Opcional
```bash
# Opción 1: Docker
docker run -p 6333:6333 qdrant/qdrant

# Opción 2: Instalación local
# Ver: https://qdrant.tech/documentation/quick-start/
```

---

## ⚙️ Configuración Detallada

### Variables de Entorno (.env)

```env
# ===== OLLAMA (LLM Local) =====
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=tinyllama
EMBEDDING_MODEL=all-minilm

# ===== APLICACIÓN =====
NEXT_PUBLIC_APP_URL=http://localhost:3000

# ===== JWT =====
JWT_SECRET=tu-secreto-jwt-seguro-aqui

# ===== APIs EXTERNAS (Opcional) =====
# COHERE_API_KEY=tu-clave-cohere
# HF_API_KEY=tu-clave-hugging-face
# LANGTRACE_API_KEY=tu-clave-langtrace

# ===== STRIPE (Opcional) =====
# STRIPE_SECRET_KEY=tu-clave-stripe
# NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=tu-clave-publica-stripe

# ===== REDIS/UPSTASH (Opcional) =====
# KV_URL=tu-url-redis
# KV_REST_API_TOKEN=tu-token-redis
```

### Configuración de Qdrant

Editar `justicio/src/config.yaml`:
```yaml
vector_store: "qdrant"
qdrant_url: "http://localhost:6333"
qdrant_collections:
  - justicio
  - boe
  - boa
```

### Configuración de BMAD

El proyecto incluye BMAD framework para desarrollo asistido por IA. Los agentes están en:
- `bmad/bmm/agents/` - Agentes especializados (analyst, architect, dev, etc.)
- `bmad/bmm/workflows/` - Flujos de trabajo predefinidos
- `.windsurfrules` - Configuración para Windsurf IDE

**Uso en Windsurf:**
```
*agents          # Listar agentes disponibles
*party           # Iniciar sesión colaborativa
*analyst         # Activar agente analista
*architect       # Activar agente arquitecto
*dev             # Activar agente desarrollador
```

---

## 🎮 Uso del Sistema

### Frontend (Interfaz de Usuario)

#### Páginas Principales
- `/` - Página de inicio
- `/login` - Autenticación
- `/ia` - Generador de contenido con IA
- `/tests` - Generador de tests
- `/mapas` - Generador de mapas mentales
- `/temario` - Temario estructurado
- `/comunidad` - Comunidad de estudiantes
- `/comparador` - Comparador de leyes

### Backend RAG (API Justicio)

#### Endpoints Principales

**1. Búsqueda Semántica**
```bash
curl "http://localhost:8000/semantic_search?input_query=¿Qué%20es%20la%20Seguridad%20Social?"
```

**2. Question Answering con RAG**
```bash
curl "http://localhost:8000/qa?input_query=¿Cuáles%20son%20los%20requisitos%20para%20la%20jubilación?"
```

**3. Health Check**
```bash
curl http://localhost:8000/healthcheck
```

**Documentación Interactiva:**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### ETL para Cargar Documentos

```bash
cd justicio
python -m src.etls.boe.load  # Cargar documentos del BOE
python -m src.etls.boa.load  # Cargar documentos del BOA
```

---

## 📁 Estructura del Proyecto

### Frontend (Next.js)
```
app/
├── api/                    # API Routes
│   ├── ia/                # Endpoints de IA
│   ├── stripe/            # Pagos
│   └── pocketbase/        # Autenticación
├── login/                 # Página de login
├── ia/                    # Generador IA
├── tests/                 # Generador de tests
├── mapas/                 # Mapas mentales
├── temario/               # Temario
└── comunidad/             # Comunidad

components/
├── ui/                    # Componentes shadcn/ui
├── auth/                  # Componentes de autenticación
├── ai-test-generator.tsx
├── ai-mindmap-generator.tsx
└── ...

lib/
├── pocketbase.ts          # Cliente PocketBase
├── ai-service.ts          # Servicios de IA
├── boe-agent-service.ts   # Servicio BOE
└── utils.ts               # Utilidades
```

### Backend Python (Justicio)
```
justicio/
├── src/
│   ├── service/
│   │   └── main.py        # FastAPI app principal
│   ├── llm/
│   │   └── ollama_client.py
│   ├── etls/              # ETL para diferentes fuentes
│   │   ├── boe/           # Boletín Oficial del Estado
│   │   ├── boa/           # Boletín Oficial de Aragón
│   │   ├── boja/          # Boletín Oficial de Andalucía
│   │   └── common/        # Utilidades comunes
│   ├── initialize.py      # Inicialización de servicios
│   └── utils.py
├── benchmark/             # Tests de rendimiento
├── tests/                 # Tests unitarios
└── requirements.txt       # Dependencias Python
```

### BMAD Framework
```
bmad/
└── bmm/
    ├── agents/            # Agentes especializados
    │   ├── analyst.md
    │   ├── architect.md
    │   ├── dev.md
    │   └── ...
    ├── tasks/             # Tareas definidas
    ├── workflows/         # Flujos de trabajo
    └── config.yaml        # Configuración del proyecto
```

---

## 🛠️ Tecnologías

### Frontend
- **Next.js 15** - Framework React
- **TypeScript** - Tipado estático
- **Tailwind CSS** - Estilos
- **shadcn/ui** - Componentes UI
- **PocketBase** - Backend y autenticación
- **Lucide React** - Iconos

### Backend
- **FastAPI** - Framework web Python
- **Qdrant** - Base de datos vectorial
- **LangChain** - Framework para LLMs
- **Ollama** - LLM local
- **Transformers** - Modelos de Hugging Face
- **BeautifulSoup** - Web scraping
- **Locust** - Load testing

### IA y ML
- **RAG (Retrieval-Augmented Generation)**
- **Vector embeddings** con all-minilm
- **LLM local** con Ollama (tinyllama, llama2, etc.)
- **Cohere** - API de IA (opcional)

### DevOps y Herramientas
- **BMAD Framework** - Desarrollo asistido por IA
- **Git** - Control de versiones
- **Docker** - Contenedorización (opcional)
- **pnpm** - Gestor de paquetes

---

## 🧪 Testing

### Tests del Frontend
```bash
pnpm test
```

### Tests del Backend
```bash
cd justicio
pytest tests/
```

### Load Testing
```bash
cd justicio/benchmark
locust -f benchmark.py
# Acceder a http://localhost:8089
```

---

## 📚 Documentación Adicional

- **BMAD Framework:** Ver `bmad_readme.md` y `main_bmad_readme.md`
- **Justicio API:** Ver `justicio/README.md`
- **BOE API:** Ver `BOE_API/README.md`
- **Frontend:** Ver `README.md` (original)

---

## 🤝 Contribución

### Flujo de Trabajo con BMAD

1. **Activar agente apropiado:**
   ```
   *analyst    # Para análisis
   *architect  # Para diseño
   *dev        # Para implementación
   ```

2. **Crear rama:**
   ```bash
   git checkout -b feature/nueva-funcionalidad
   ```

3. **Desarrollar y commitear:**
   ```bash
   git add .
   git commit -m "feat: descripción del cambio"
   ```

4. **Push y Pull Request:**
   ```bash
   git push origin feature/nueva-funcionalidad
   ```

### Convenciones de Commits
- `feat:` - Nueva funcionalidad
- `fix:` - Corrección de bugs
- `docs:` - Documentación
- `style:` - Formato de código
- `refactor:` - Refactorización
- `test:` - Tests
- `chore:` - Mantenimiento

---

## 🔒 Seguridad

- ✅ **No hay credenciales hardcodeadas** en el código
- ✅ Todas las claves sensibles usan **variables de entorno**
- ✅ `.gitignore` configurado correctamente
- ✅ JWT para autenticación segura
- ✅ Validación de entrada en APIs

**IMPORTANTE:** Nunca commitear archivos `.env` con credenciales reales.

---

## 📝 Licencia

Este proyecto es privado. Todos los derechos reservados.

---

## 👥 Autores

- **Espasiko** - Desarrollo principal

---

## 🆘 Soporte

Para problemas o preguntas:
1. Revisar la documentación
2. Buscar en issues existentes
3. Crear un nuevo issue con detalles

---

## 🎯 Roadmap

### Próximas Funcionalidades
- [ ] Modo offline con PWA
- [ ] Notificaciones push
- [ ] Gamificación y badges
- [ ] Integración con más fuentes de datos
- [ ] App móvil nativa
- [ ] Sistema de recomendaciones personalizado

### Mejoras Técnicas
- [ ] Optimización de embeddings
- [ ] Cache distribuido con Redis
- [ ] Monitoreo con Grafana
- [ ] CI/CD con GitHub Actions
- [ ] Tests E2E con Playwright

---

**¡Gracias por usar OPOSIA! 🚀**
