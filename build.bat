@echo off
REM Script de build para Windows
REM Copia los módulos necesarios y instala dependencias

echo Configurando API...

REM Copiar módulos desde la raíz del proyecto
if exist "..\modules" (
    echo Copiando módulos...
    xcopy /E /I /Y "..\modules" "modules"
    echo Módulos copiados
) else (
    echo No se encontró la carpeta modules en la raíz
)

REM Instalar dependencias
echo Instalando dependencias...
pip install -r requirements.txt

echo Build completado

