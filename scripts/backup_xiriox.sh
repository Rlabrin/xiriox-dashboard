#!/bin/bash
# Script de Backup Automatico para Xiriox
# Creado: 27 Enero 2026

# Configuracion
BACKUP_DIR="/home/rolando_labrin_xiriox_com/backups"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=7
GCS_BUCKET="gs://arched-media-262219-backups"

# Crear directorio si no existe
mkdir -p $BACKUP_DIR

echo "=========================================="
echo "Iniciando backup - $DATE"
echo "=========================================="

# 1. Backup de la base de datos Odoo principal
echo "[1/4] Respaldando base de datos Odoo..."
docker exec db pg_dump -U odoo "erp.xiriox.com" | gzip > "$BACKUP_DIR/odoo_db_$DATE.sql.gz"
if [ $? -eq 0 ]; then
    echo "OK - Backup Odoo completado"
else
    echo "ERROR - Backup Odoo fallo"
fi

# 2. Backup de Superset
echo "[2/4] Respaldando Superset..."
docker cp xiriox_superset:/app/superset_home "$BACKUP_DIR/superset_$DATE"
if [ $? -eq 0 ]; then
    tar -czf "$BACKUP_DIR/superset_$DATE.tar.gz" -C "$BACKUP_DIR" "superset_$DATE"
    rm -rf "$BACKUP_DIR/superset_$DATE"
    echo "OK - Backup Superset completado"
else
    echo "ERROR - Backup Superset fallo"
fi

# 3. Backup del Dashboard
echo "[3/4] Respaldando Dashboard..."
cd ~/xiriox-dashboard
git bundle create "$BACKUP_DIR/dashboard_$DATE.bundle" --all
if [ $? -eq 0 ]; then
    echo "OK - Backup Dashboard completado"
else
    echo "ERROR - Backup Dashboard fallo"
fi

# 4. Subir a Google Cloud Storage (si gsutil esta disponible)
echo "[4/4] Subiendo a Google Cloud Storage..."
if command -v gsutil &> /dev/null; then
    gsutil -m cp "$BACKUP_DIR/*_$DATE*" "$GCS_BUCKET/"
    echo "OK - Subido a GCS"
else
    echo "SKIP - gsutil no disponible"
fi

# 5. Limpiar backups antiguos locales
echo "[5/5] Limpiando backups antiguos..."
find $BACKUP_DIR -type f -mtime +$RETENTION_DAYS -delete

# Mostrar resumen
echo ""
echo "=========================================="
echo "Backup completado - $(date)"
du -sh $BACKUP_DIR
echo "=========================================="
