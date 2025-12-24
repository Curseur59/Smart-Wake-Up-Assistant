#!/usr/bin/with-contenv bashio

# Configuration du niveau de log
CONFIG_PATH=/data/options.json
LOG_LEVEL=$(bashio::config 'log_level')

bashio::log.info "Démarrage de Smart Wake Up Assistant..."
bashio::log.info "Niveau de log: ${LOG_LEVEL}"

# Récupérer le token Home Assistant
SUPERVISOR_TOKEN="${SUPERVISOR_TOKEN}"
export SUPERVISOR_TOKEN

# Démarrer l'application Python
exec python3 /app/main.py
