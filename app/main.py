import asyncio
import json
import logging
import os
import sys
from datetime import datetime, time
from typing import Dict, List, Optional

import aiohttp
import schedule
from flask import Flask, jsonify, render_template_string, request

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HomeAssistantAPI:
    """Client pour interagir avec l'API Home Assistant"""
    
    def __init__(self, token: str, url: str = "http://supervisor/core"):
        self.token = token
        self.url = url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    async def call_service(self, domain: str, service: str, entity_id: str, **kwargs):
        """Appelle un service Home Assistant"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.url}/api/services/{domain}/{service}"
            data = {"entity_id": entity_id, **kwargs}
            
            try:
                async with session.post(url, headers=self.headers, json=data) as response:
                    if response.status == 200:
                        logger.info(f"Service {domain}.{service} appelé avec succès pour {entity_id}")
                        return await response.json()
                    else:
                        logger.error(f"Erreur lors de l'appel du service: {response.status}")
                        return None
            except Exception as e:
                logger.error(f"Exception lors de l'appel du service: {e}")
                return None
    
    async def get_state(self, entity_id: str):
        """Récupère l'état d'une entité"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.url}/api/states/{entity_id}"
            
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Erreur lors de la récupération de l'état: {response.status}")
                        return None
            except Exception as e:
                logger.error(f"Exception lors de la récupération de l'état: {e}")
                return None
    
    async def get_all_states(self):
        """Récupère tous les états des entités"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.url}/api/states"
            
            try:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Erreur lors de la récupération des états: {response.status}")
                        return []
            except Exception as e:
                logger.error(f"Exception lors de la récupération des états: {e}")
                return []


class SunriseSimulator:
    """Simule le lever du soleil avec WLED"""
    
    def __init__(self, ha_api: HomeAssistantAPI, wled_entities: List[str]):
        self.ha_api = ha_api
        self.wled_entities = wled_entities
    
    async def start_sunrise(self, duration_minutes: int = 30):
        """Démarre la simulation de lever de soleil"""
        logger.info(f"Démarrage du lever de soleil sur {duration_minutes} minutes")
        
        steps = 20  # Nombre d'étapes pour la transition
        step_duration = (duration_minutes * 60) / steps
        
        for entity in self.wled_entities:
            # Allumer WLED avec luminosité minimale
            await self.ha_api.call_service(
                "light", "turn_on", entity,
                brightness=1,
                rgb_color=[255, 100, 0]  # Orange chaud
            )
        
        # Augmenter progressivement la luminosité et changer la couleur
        for step in range(1, steps + 1):
            await asyncio.sleep(step_duration)
            
            brightness = int((step / steps) * 255)
            
            # Transition de l'orange au jaune puis au blanc
            if step < steps / 2:
                # Orange vers jaune
                progress = (step / (steps / 2))
                red = 255
                green = int(100 + (155 * progress))
                blue = 0
            else:
                # Jaune vers blanc
                progress = ((step - steps / 2) / (steps / 2))
                red = 255
                green = 255
                blue = int(255 * progress)
            
            for entity in self.wled_entities:
                await self.ha_api.call_service(
                    "light", "turn_on", entity,
                    brightness=brightness,
                    rgb_color=[red, green, blue],
                    transition=step_duration
                )
            
            logger.debug(f"Étape {step}/{steps} - Luminosité: {brightness}")
        
        logger.info("Lever de soleil terminé")
    
    async def start_sunset(self, duration_minutes: int = 30):
        """Démarre la simulation de coucher de soleil"""
        logger.info(f"Démarrage du coucher de soleil sur {duration_minutes} minutes")
        
        steps = 20
        step_duration = (duration_minutes * 60) / steps
        
        # Diminuer progressivement la luminosité et changer la couleur
        for step in range(steps, 0, -1):
            brightness = int((step / steps) * 255)
            
            # Transition du blanc au jaune puis à l'orange/rouge
            if step > steps / 2:
                # Blanc vers jaune
                progress = 1 - ((step - steps / 2) / (steps / 2))
                red = 255
                green = 255
                blue = int(255 * (1 - progress))
            else:
                # Jaune vers orange/rouge
                progress = 1 - (step / (steps / 2))
                red = 255
                green = int(255 - (155 * progress))
                blue = 0
            
            for entity in self.wled_entities:
                await self.ha_api.call_service(
                    "light", "turn_on", entity,
                    brightness=brightness,
                    rgb_color=[red, green, blue],
                    transition=step_duration
                )
            
            await asyncio.sleep(step_duration)
            logger.debug(f"Étape {step}/{steps} - Luminosité: {brightness}")
        
        # Éteindre les lumières
        for entity in self.wled_entities:
            await self.ha_api.call_service("light", "turn_off", entity)
        
        logger.info("Coucher de soleil terminé")


class AlarmManager:
    """Gère les alarmes de réveil"""
    
    def __init__(self, ha_api: HomeAssistantAPI, sunrise_sim: SunriseSimulator, config: Dict):
        self.ha_api = ha_api
        self.sunrise_sim = sunrise_sim
        self.config = config
        self.alarms = config.get('alarms', [])
        self.active_alarms = {}
        self.media_player = config.get('media_player_entity', 'media_player.speaker')
    
    def schedule_alarms(self):
        """Planifie toutes les alarmes actives"""
        schedule.clear()
        
        for alarm in self.alarms:
            if alarm.get('enabled', False):
                alarm_time = alarm.get('time')
                days = alarm.get('days', [])
                
                if not alarm_time:
                    continue
                
                # Si aucun jour spécifié, tous les jours
                if not days:
                    schedule.every().day.at(alarm_time).do(
                        lambda a=alarm: asyncio.create_task(self.trigger_alarm(a))
                    )
                else:
                    # Planifier pour les jours spécifiés
                    day_mapping = {
                        'lundi': schedule.every().monday,
                        'mardi': schedule.every().tuesday,
                        'mercredi': schedule.every().wednesday,
                        'jeudi': schedule.every().thursday,
                        'vendredi': schedule.every().friday,
                        'samedi': schedule.every().saturday,
                        'dimanche': schedule.every().sunday
                    }
                    
                    for day in days:
                        day_lower = day.lower()
                        if day_lower in day_mapping:
                            day_mapping[day_lower].at(alarm_time).do(
                                lambda a=alarm: asyncio.create_task(self.trigger_alarm(a))
                            )
                
                logger.info(f"Alarme planifiée: {alarm.get('name')} à {alarm_time}")
    
    async def trigger_alarm(self, alarm: Dict):
        """Déclenche une alarme"""
        alarm_name = alarm.get('name', 'Sans nom')
        logger.info(f"Déclenchement de l'alarme: {alarm_name}")
        
        # Démarrer le lever de soleil
        sunrise_duration = alarm.get('sunrise_duration', 30)
        await self.sunrise_sim.start_sunrise(sunrise_duration)
        
        # Jouer le son
        sound = alarm.get('sound')
        volume = alarm.get('volume', 50)
        
        if sound:
            await self.play_sound(sound, volume)
    
    async def play_sound(self, sound: str, volume: int):
        """Joue un son via Home Assistant"""
        logger.info(f"Lecture du son: {sound} à volume {volume}% sur {self.media_player}")
        
        await self.ha_api.call_service(
            "media_player", "play_media",
            self.media_player,
            media_content_id=sound,
            media_content_type="music"
        )
        
        await self.ha_api.call_service(
            "media_player", "volume_set",
            self.media_player,
            volume_level=volume / 100
        )


class SmartWakeUpApp:
    """Application principale"""
    
    def __init__(self):
        # Charger la configuration
        self.config = self.load_config()
        
        # Initialiser les composants
        token = os.getenv('SUPERVISOR_TOKEN')
        if not token:
            logger.error("SUPERVISOR_TOKEN non trouvé!")
            sys.exit(1)
        
        self.ha_api = HomeAssistantAPI(token)
        self.sunrise_sim = SunriseSimulator(
            self.ha_api,
            self.config.get('wled_entities', [])
        )
        self.alarm_manager = AlarmManager(self.ha_api, self.sunrise_sim, self.config)
        
        # Interface Web Flask
        self.flask_app = Flask(__name__)
        self.setup_routes()
    
    def load_config(self) -> Dict:
        """Charge la configuration depuis le fichier options.json"""
        config_path = '/data/options.json'
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                logger.info("Configuration chargée avec succès")
                return config
        except Exception as e:
            logger.error(f"Erreur lors du chargement de la configuration: {e}")
            return {}
    
    def setup_routes(self):
        """Configure les routes Flask"""
        
        @self.flask_app.route('/')
        def index():
            """Page d'accueil"""
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Smart Wake Up Assistant</title>
                <meta charset="UTF-8">
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                    h1 { color: #1976d2; }
                    h2 { color: #424242; margin-top: 30px; }
                    .alarm { 
                        border: 1px solid #ccc; 
                        padding: 15px; 
                        margin: 10px 0; 
                        border-radius: 5px; 
                        background: white;
                    }
                    .enabled { border-left: 5px solid #4caf50; }
                    .disabled { border-left: 5px solid #f44336; }
                    .config-section {
                        background: white;
                        padding: 20px;
                        border-radius: 5px;
                        margin: 20px 0;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }
                    .info-box {
                        background: #e3f2fd;
                        padding: 15px;
                        border-radius: 5px;
                        margin: 15px 0;
                        border-left: 4px solid #2196f3;
                    }
                    button {
                        background: #1976d2;
                        color: white;
                        border: none;
                        padding: 10px 20px;
                        border-radius: 5px;
                        cursor: pointer;
                        margin: 5px;
                        font-size: 16px;
                    }
                    button:hover { background: #1565c0; }
                    select, input {
                        padding: 8px;
                        margin: 5px;
                        border: 1px solid #ccc;
                        border-radius: 4px;
                        font-size: 14px;
                    }
                    .entity-list {
                        max-height: 200px;
                        overflow-y: auto;
                        border: 1px solid #ddd;
                        padding: 10px;
                        border-radius: 4px;
                        background: white;
                    }
                    .entity-item {
                        padding: 5px;
                        margin: 2px 0;
                        cursor: pointer;
                    }
                    .entity-item:hover { background: #f0f0f0; }
                    .selected { background: #e8f5e9 !important; }
                </style>
            </head>
            <body>
                <h1>🌅 Smart Wake Up Assistant</h1>
                
                <div class="config-section">
                    <h2>🔧 Configuration</h2>
                    <div class="info-box">
                        <strong>📢 Media Player:</strong> <span id="currentMediaPlayer">Chargement...</span>
                    </div>
                    <div class="info-box">
                        <strong>💡 WLED:</strong> <span id="currentWled">Chargement...</span>
                    </div>
                    <button onclick="showEntitySelector()">📝 Modifier la configuration</button>
                </div>
                
                <div id="entitySelector" class="config-section" style="display: none;">
                    <h2>Sélection des entités</h2>
                    
                    <h3>🔊 Media Players disponibles</h3>
                    <div id="mediaPlayerList" class="entity-list"></div>
                    
                    <h3>💡 WLED disponibles</h3>
                    <div id="wledList" class="entity-list"></div>
                    
                    <p style="color: #666; font-style: italic;">
                        ⚠️ Note: Les modifications doivent être sauvegardées dans la configuration de l'add-on
                    </p>
                </div>
                
                <div class="config-section">
                    <h2>⏰ Alarmes configurées</h2>
                    <div id="alarms"></div>
                </div>
                
                <div class="config-section">
                    <h2>🧪 Actions manuelles</h2>
                    <button onclick="testSunrise()">🌄 Tester lever de soleil (5 min)</button>
                    <button onclick="testSunset()">🌇 Tester coucher de soleil (5 min)</button>
                </div>
                
                <script>
                    let entities = [];
                    
                    // Charger la configuration actuelle
                    fetch('/api/config')
                        .then(r => r.json())
                        .then(data => {
                            document.getElementById('currentMediaPlayer').textContent = data.media_player || 'Non configuré';
                            document.getElementById('currentWled').textContent = 
                                data.wled_entities.length > 0 ? data.wled_entities.join(', ') : 'Aucun configuré';
                        });
                    
                    // Charger les alarmes
                    fetch('/api/alarms')
                        .then(r => r.json())
                        .then(data => {
                            const container = document.getElementById('alarms');
                            if (data.alarms.length === 0) {
                                container.innerHTML = '<p style="color: #999;">Aucune alarme configurée</p>';
                                return;
                            }
                            data.alarms.forEach(alarm => {
                                const div = document.createElement('div');
                                div.className = 'alarm ' + (alarm.enabled ? 'enabled' : 'disabled');
                                div.innerHTML = `
                                    <h3>${alarm.name}</h3>
                                    <p>⏰ ${alarm.time} - ${alarm.days.join(', ')}</p>
                                    <p>🌅 Durée: ${alarm.sunrise_duration} min | 🔊 Volume: ${alarm.volume}%</p>
                                    <p>État: ${alarm.enabled ? '✅ Activée' : '❌ Désactivée'}</p>
                                `;
                                container.appendChild(div);
                            });
                        });
                    
                    function showEntitySelector() {
                        const selector = document.getElementById('entitySelector');
                        if (selector.style.display === 'none') {
                            selector.style.display = 'block';
                            loadEntities();
                        } else {
                            selector.style.display = 'none';
                        }
                    }
                    
                    function loadEntities() {
                        fetch('/api/entities')
                            .then(r => r.json())
                            .then(data => {
                                entities = data;
                                displayMediaPlayers(data.media_players);
                                displayWledDevices(data.wled);
                            });
                    }
                    
                    function displayMediaPlayers(mediaPlayers) {
                        const container = document.getElementById('mediaPlayerList');
                        container.innerHTML = '';
                        
                        if (mediaPlayers.length === 0) {
                            container.innerHTML = '<p style="color: #999;">Aucun media player trouvé</p>';
                            return;
                        }
                        
                        mediaPlayers.forEach(mp => {
                            const div = document.createElement('div');
                            div.className = 'entity-item';
                            div.innerHTML = `<strong>${mp.entity_id}</strong><br><small>${mp.name}</small>`;
                            div.onclick = () => copyToClipboard(mp.entity_id, 'Media Player');
                            container.appendChild(div);
                        });
                    }
                    
                    function displayWledDevices(wledDevices) {
                        const container = document.getElementById('wledList');
                        container.innerHTML = '';
                        
                        if (wledDevices.length === 0) {
                            container.innerHTML = '<p style="color: #999;">Aucun dispositif WLED trouvé</p>';
                            return;
                        }
                        
                        wledDevices.forEach(wled => {
                            const div = document.createElement('div');
                            div.className = 'entity-item';
                            div.innerHTML = `<strong>${wled.entity_id}</strong><br><small>${wled.name}</small>`;
                            div.onclick = () => copyToClipboard(wled.entity_id, 'WLED');
                            container.appendChild(div);
                        });
                    }
                    
                    function copyToClipboard(text, type) {
                        navigator.clipboard.writeText(text).then(() => {
                            alert(`✅ ${type} copié: ${text}\n\nCollez cet ID dans la configuration de l'add-on`);
                        });
                    }
                    
                    function testSunrise() {
                        fetch('/api/test/sunrise', {method: 'POST'})
                            .then(r => r.json())
                            .then(data => alert(data.message));
                    }
                    
                    function testSunset() {
                        fetch('/api/test/sunset', {method: 'POST'})
                            .then(r => r.json())
                            .then(data => alert(data.message));
                    }
                </script>
            </body>
            </html>
            """
            return render_template_string(html)
        
        @self.flask_app.route('/api/config')
        def get_config():
            """Retourne la configuration actuelle"""
            return jsonify({
                'media_player': self.config.get('media_player_entity'),
                'wled_entities': self.config.get('wled_entities', [])
            })
        
        @self.flask_app.route('/api/entities')
        def get_entities():
            """Retourne les entités disponibles"""
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                states = loop.run_until_complete(self.ha_api.get_all_states())
                
                media_players = []
                wled_devices = []
                
                for state in states:
                    entity_id = state.get('entity_id', '')
                    
                    if entity_id.startswith('media_player.'):
                        media_players.append({
                            'entity_id': entity_id,
                            'name': state.get('attributes', {}).get('friendly_name', entity_id)
                        })
                    
                    if entity_id.startswith('light.') and 'wled' in entity_id.lower():
                        wled_devices.append({
                            'entity_id': entity_id,
                            'name': state.get('attributes', {}).get('friendly_name', entity_id)
                        })
                
                return jsonify({
                    'media_players': media_players,
                    'wled': wled_devices
                })
            finally:
                loop.close()
        
        @self.flask_app.route('/api/alarms')
        def get_alarms():
            """Retourne la liste des alarmes"""
            return jsonify({'alarms': self.config.get('alarms', [])})
        
        @self.flask_app.route('/api/test/sunrise', methods=['POST'])
        def test_sunrise():
            """Test manuel du lever de soleil"""
            asyncio.create_task(self.sunrise_sim.start_sunrise(5))  # 5 minutes pour test
            return jsonify({'message': 'Test du lever de soleil démarré (5 min)'})
        
        @self.flask_app.route('/api/test/sunset', methods=['POST'])
        def test_sunset():
            """Test manuel du coucher de soleil"""
            asyncio.create_task(self.sunrise_sim.start_sunset(5))  # 5 minutes pour test
            return jsonify({'message': 'Test du coucher de soleil démarré (5 min)'})
    
    async def run_schedule_checker(self):
        """Vérifie les alarmes planifiées"""
        while True:
            schedule.run_pending()
            await asyncio.sleep(1)
    
    def run(self):
        """Lance l'application"""
        logger.info("Démarrage de Smart Wake Up Assistant")
        
        # Planifier les alarmes
        self.alarm_manager.schedule_alarms()
        
        # Créer la boucle d'événements
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Lancer le vérificateur d'alarmes en arrière-plan
        loop.create_task(self.run_schedule_checker())
        
        # Lancer le serveur Flask dans un thread séparé
        from threading import Thread
        flask_thread = Thread(
            target=lambda: self.flask_app.run(host='0.0.0.0', port=8099, debug=False)
        )
        flask_thread.daemon = True
        flask_thread.start()
        
        logger.info("Application démarrée - Interface Web disponible sur le port 8099")
        
        try:
            loop.run_forever()
        except KeyboardInterrupt:
            logger.info("Arrêt de l'application")
        finally:
            loop.close()


if __name__ == '__main__':
    app = SmartWakeUpApp()
    app.run()
