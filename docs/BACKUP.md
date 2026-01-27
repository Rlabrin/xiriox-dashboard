# Sistema de Backups - Xiriox

## Descripcion
Sistema automatizado de backups para la infraestructura Xiriox.

## Componentes respaldados
- Base de datos Odoo (PostgreSQL)
- Configuracion de Superset
- Codigo del Dashboard

## Ejecucion
- **Automatica**: Cron job a las 3:00 AM
- **Manual**: `~/backup_xiriox.sh`

## Restauracion
Ver comandos en el script `scripts/backup_xiriox.sh`

Creado: 27 Enero 2026
