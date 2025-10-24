#!/bin/bash

# Script para iniciar el sistema con docker-compose

echo "=== Iniciando Sistema de Datos Sintéticos ==="

# Verificar que existe .env
if [ ! -f .env ]; then
    echo "❌ Archivo .env no encontrado"
    echo "📋 Copia env.example a .env y configura las variables:"
    echo "   cp env.example .env"
    echo "   # Edita .env con tus credenciales AWS"
    exit 1
fi

# Crear directorios necesarios
mkdir -p outputs knowledge/guidelines knowledge/manuals

echo "🐳 Iniciando contenedores..."
docker-compose up -d

echo "⏳ Esperando que los servicios estén listos..."
sleep 10

echo "🔍 Verificando estado de los servicios..."
docker-compose ps

echo "📊 Inicializando base de datos vectorial..."
docker-compose exec api python scripts/init-db.py

echo "✅ Sistema iniciado correctamente!"
echo ""
echo "🌐 API disponible en: http://localhost:8000"
echo "🗄️  ChromaDB disponible en: http://localhost:8001"
echo "📚 Documentación API: http://localhost:8000/docs"
echo ""
echo "Para ver logs: docker-compose logs -f"
echo "Para detener: docker-compose down"
