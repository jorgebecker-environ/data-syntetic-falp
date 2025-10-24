# Script para iniciar el sistema con docker-compose (PowerShell)

Write-Host "=== Iniciando Sistema de Datos Sintéticos ===" -ForegroundColor Green

# Verificar que existe .env
if (-not (Test-Path ".env")) {
    Write-Host "❌ Archivo .env no encontrado" -ForegroundColor Red
    Write-Host "📋 Copia env.example a .env y configura las variables:" -ForegroundColor Yellow
    Write-Host "   Copy-Item env.example .env" -ForegroundColor Cyan
    Write-Host "   # Edita .env con tus credenciales AWS" -ForegroundColor Cyan
    exit 1
}

# Crear directorios necesarios
New-Item -ItemType Directory -Force -Path "outputs" | Out-Null
New-Item -ItemType Directory -Force -Path "knowledge\guidelines" | Out-Null
New-Item -ItemType Directory -Force -Path "knowledge\manuals" | Out-Null

Write-Host "🐳 Iniciando contenedores..." -ForegroundColor Blue
docker-compose up -d

Write-Host "⏳ Esperando que los servicios estén listos..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host "🔍 Verificando estado de los servicios..." -ForegroundColor Blue
docker-compose ps

Write-Host "📊 Inicializando base de datos vectorial..." -ForegroundColor Blue
docker-compose exec api python scripts/init-db.py

Write-Host "✅ Sistema iniciado correctamente!" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 API disponible en: http://localhost:8000" -ForegroundColor Cyan
Write-Host "🗄️  ChromaDB disponible en: http://localhost:8001" -ForegroundColor Cyan
Write-Host "📚 Documentación API: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para ver logs: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "Para detener: docker-compose down" -ForegroundColor Yellow
