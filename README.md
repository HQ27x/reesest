# ESET KeyGen API

API REST para generar licencias ESET.

## 📁 Estructura

```
api/
├── app.py              # Aplicación principal FastAPI
├── api_service.py      # Servicio de generación de licencias
├── requirements.txt    # Dependencias Python
├── runtime.txt         # Versión de Python para Render
├── Procfile           # Comando de inicio para Render
├── setup.py           # Script para copiar módulos
├── build.sh           # Script de build para Linux/Mac
├── build.bat          # Script de build para Windows
└── modules/           # Módulos copiados (se crean durante el build)
    ├── EmailAPIs.py
    ├── EsetTools.py
    ├── SharedTools.py
    ├── WebDriverInstaller.py
    └── ...
```

## 🚀 Instalación Local

1. **Copia los módulos necesarios** (si no están ya en `api/modules/`):
```bash
python setup.py
```

O manualmente:
```bash
# En Windows
xcopy /E /I /Y ..\modules modules

# En Linux/Mac
cp -r ../modules ./modules
```

2. **Instala las dependencias**:
```bash
pip install -r requirements.txt
```

3. **Inicia el servidor**:
```bash
python app.py
```

O usando uvicorn directamente:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

La API estará disponible en: `http://localhost:8000`

## 📚 Documentación

Una vez que el servidor esté corriendo, puedes acceder a:
- **Documentación interactiva (Swagger)**: `http://localhost:8000/docs`
- **Documentación alternativa (ReDoc)**: `http://localhost:8000/redoc`

## 🔌 Endpoints

- `GET /` - Estado de la API
- `GET /health` - Health check
- `GET /license-types` - Tipos de licencia disponibles
- `POST /generate-license` - Genera una licencia ESET

## 🌐 Deployment en Render

### Opción 1: Usando render.yaml (Recomendado)

Render detectará automáticamente el archivo `render.yaml` en la raíz del proyecto y configurará todo.

### Opción 2: Configuración Manual

1. Conecta tu repositorio a Render
2. Selecciona "Web Service"
3. Configura:
   - **Root Directory**: `api`
   - **Build Command**: 
     ```bash
     if [ -d "../modules" ]; then cp -r ../modules ./modules; fi && pip install -r requirements.txt
     ```
   - **Start Command**: 
     ```bash
     uvicorn app:app --host 0.0.0.0 --port $PORT
     ```
   - **Health Check Path**: `/health`
4. Variables de entorno:
   - `PORT`: Automáticamente proporcionada por Render
   - `ALLOWED_ORIGINS`: URLs permitidas para CORS (opcional)

## ⚙️ Variables de Entorno

- `PORT`: Puerto del servidor (Render lo proporciona automáticamente)
- `ALLOWED_ORIGINS`: URLs permitidas para CORS, separadas por comas (ej: `https://tu-web.onrender.com`)

## 📝 Notas Importantes

1. **Módulos**: Los módulos se copian automáticamente durante el build en Render. Si ejecutas localmente, usa `setup.py` o copia manualmente la carpeta `modules/`.

2. **CORS**: Por defecto permite todos los orígenes (`*`). En producción, configura `ALLOWED_ORIGINS` con la URL de tu web.

3. **Render Free Tier**: El servicio puede entrar en "sleep" después de 15 minutos de inactividad. Considera usar un servicio de ping para mantenerlo activo.

## 🐛 Solución de Problemas

### Error: "No module named 'modules'"
- Asegúrate de que la carpeta `modules/` esté en `api/`
- Ejecuta `python setup.py` para copiar los módulos

### Error de CORS
- Verifica que `ALLOWED_ORIGINS` incluya la URL exacta de tu web
- Asegúrate de que no haya espacios en las URLs

### La API no inicia en Render
- Verifica los logs en Render
- Asegúrate de que el build command copie los módulos correctamente
- Verifica que todas las dependencias estén en `requirements.txt`
