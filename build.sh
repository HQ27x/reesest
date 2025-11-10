#!/bin/bash
# Script de build para Render
# Copia los módulos necesarios y instala dependencias

echo "🔧 Configurando API..."

# Copiar módulos desde la raíz del proyecto
if [ -d "../modules" ]; then
    echo "📦 Copiando módulos..."
    cp -r ../modules ./modules
    echo "✓ Módulos copiados"
else
    echo "⚠️  No se encontró la carpeta modules en la raíz"
fi

# Instalar dependencias
echo "📥 Instalando dependencias..."
pip install -r requirements.txt

echo "✅ Build completado"

