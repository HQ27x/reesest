# Estructura de la Carpeta API

Esta carpeta contiene todo lo necesario para ejecutar la API REST de ESET KeyGen.

## 📁 Archivos Principales

### Archivos de Aplicación
- **`app.py`** - Aplicación principal FastAPI con todos los endpoints
- **`api_service.py`** - Servicio que encapsula la lógica de generación de licencias

### Configuración
- **`requirements.txt`** - Dependencias de Python necesarias
- **`runtime.txt`** - Versión de Python para Render (opcional)
- **`Procfile`** - Comando de inicio para Render/Heroku
- **`.gitignore`** - Archivos a ignorar en Git

### Scripts de Build
- **`setup.py`** - Script Python para copiar módulos (uso local)
- **`build.sh`** - Script de build para Linux/Mac
- **`build.bat`** - Script de build para Windows

### Documentación
- **`README.md`** - Documentación completa de la API
- **`ESTRUCTURA.md`** - Este archivo

## 📦 Módulos (se crean durante el build)

La carpeta `modules/` se crea automáticamente durante el build copiando desde la raíz del proyecto. Contiene:

- `EmailAPIs.py` - APIs de email temporales
- `EsetTools.py` - Herramientas para interactuar con ESET
- `SharedTools.py` - Utilidades compartidas
- `WebDriverInstaller.py` - Instalador de webdrivers
- `ProgressBar.py` - Barra de progreso
- `MBCI.py` - Interfaz de menú (no usado en API)
- `Updater.py` - Actualizador (no usado en API)
- `__init__.py` - Inicializador del paquete

## 🔧 Cómo Funciona

1. **Localmente**: Ejecuta `python setup.py` para copiar los módulos
2. **En Render**: El build command copia automáticamente los módulos desde `../modules/`
3. **Imports**: `api_service.py` busca módulos primero en `api/modules/` y luego en la raíz del proyecto

## 📝 Notas

- Los módulos NO deben estar en Git (están en `.gitignore`)
- Se copian automáticamente durante el build en Render
- Para desarrollo local, usa `setup.py` o copia manualmente

