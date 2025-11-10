"""
API REST para ESET KeyGen
Permite generar licencias ESET desde una aplicación web
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Literal
import logging
import sys
import os

# Agregar el directorio padre al path para importar módulos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title="ESET KeyGen API",
    description="API REST para generar licencias ESET",
    version="1.0.0"
)

# Configurar CORS para permitir conexiones desde tu web
# Obtener origins permitidos desde variables de entorno
allowed_origins_str = os.environ.get("ALLOWED_ORIGINS", "*")
if allowed_origins_str == "*":
    allowed_origins = ["*"]
else:
    allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importar servicio
from api_service import LicenseGeneratorService

# Instancia del servicio
service = LicenseGeneratorService()

# Modelos de request
class LicenseRequest(BaseModel):
    """Modelo para solicitar una licencia"""
    license_type: Literal["key", "small_business_key", "advanced_key", "account", "protecthub_account"] = Field(
        default="key",
        description="Tipo de licencia a generar"
    )
    email_api: Literal["1secmail", "guerrillamail", "developermail", "mailticking", "fakemail", "inboxes", "incognitomail", "emailfake"] = Field(
        default="emailfake",
        description="API de email a utilizar"
    )
    browser: Literal["auto-detect-browser", "chrome", "firefox", "waterfox", "edge", "safari"] = Field(
        default="auto-detect-browser",
        description="Navegador a utilizar"
    )
    headless: bool = Field(
        default=True,
        description="Ejecutar navegador en modo headless"
    )

# Modelos de response
class LicenseResponse(BaseModel):
    """Modelo de respuesta con los datos de la licencia"""
    success: bool
    license_type: str
    email: Optional[str] = None
    password: Optional[str] = None
    license_name: Optional[str] = None
    license_key: Optional[str] = None
    license_out_date: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None

class StatusResponse(BaseModel):
    """Modelo de respuesta para el estado de la API"""
    status: str
    version: str

@app.get("/", response_model=StatusResponse)
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    """Endpoint de salud para verificar el estado de la API"""
    return {"status": "healthy"}

@app.post("/generate-license", response_model=LicenseResponse)
async def generate_license(request: LicenseRequest):
    """
    Genera una licencia ESET según el tipo especificado
    
    Tipos disponibles:
    - key: Licencia estándar ESET HOME
    - small_business_key: Licencia Small Business (1-5 dispositivos)
    - advanced_key: Licencia Advanced ESET PROTECT (1-25 dispositivos)
    - account: Solo crear cuenta ESET HOME
    - protecthub_account: Solo crear cuenta ESET ProtectHub
    """
    try:
        logging.info(f"Generando licencia tipo: {request.license_type}")
        
        # Convertir el tipo de licencia al formato interno
        license_type_map = {
            "key": "key",
            "small_business_key": "small_business_key",
            "advanced_key": "advanced_key",
            "account": "account",
            "protecthub_account": "protecthub_account"
        }
        
        # Convertir el navegador al formato interno
        browser_map = {
            "auto-detect-browser": "auto_detect_browser",
            "chrome": "chrome",
            "firefox": "firefox",
            "waterfox": "waterfox",
            "edge": "edge",
            "safari": "safari"
        }
        
        # Generar la licencia
        result = service.generate_license(
            license_type=license_type_map[request.license_type],
            email_api=request.email_api,
            browser=browser_map[request.browser],
            headless=request.headless
        )
        
        if result["success"]:
            return LicenseResponse(
                success=True,
                license_type=request.license_type,
                email=result.get("email"),
                password=result.get("password"),
                license_name=result.get("license_name"),
                license_key=result.get("license_key"),
                license_out_date=result.get("license_out_date"),
                message=result.get("message", "Licencia generada exitosamente")
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Error desconocido al generar la licencia")
            )
            
    except Exception as e:
        logging.error(f"Error al generar licencia: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error al generar la licencia: {str(e)}"
        )

@app.get("/license-types")
async def get_license_types():
    """Obtiene los tipos de licencia disponibles"""
    return {
        "license_types": [
            {
                "id": "key",
                "name": "ESET HOME Standard",
                "description": "Licencia estándar para ESET HOME"
            },
            {
                "id": "small_business_key",
                "name": "ESET Small Business",
                "description": "Licencia para pequeñas empresas (1-5 dispositivos)"
            },
            {
                "id": "advanced_key",
                "name": "ESET PROTECT Advanced",
                "description": "Licencia avanzada ESET PROTECT (1-25 dispositivos)"
            },
            {
                "id": "account",
                "name": "ESET HOME Account",
                "description": "Solo crear cuenta ESET HOME"
            },
            {
                "id": "protecthub_account",
                "name": "ESET ProtectHub Account",
                "description": "Solo crear cuenta ESET ProtectHub"
            }
        ],
        "email_apis": [
            "1secmail",
            "guerrillamail",
            "developermail",
            "mailticking",
            "fakemail",
            "inboxes",
            "incognitomail",
            "emailfake"
        ],
        "browsers": [
            "auto-detect-browser",
            "chrome",
            "firefox",
            "waterfox",
            "edge",
            "safari"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

