# Smart Wake Up Assistant - Add-on Home Assistant

Un add-on intelligent pour Home Assistant qui gère vos réveils avec simulation de lever/coucher de soleil via WLED et sons de la nature.

## 🌅 Fonctionnalités

- **Simulation de lever de soleil** : Transition progressive de l'obscurité à la lumière du jour avec WLED
- **Simulation de coucher de soleil** : Transition douce pour l'endormissement
- **Alarmes multiples** : Configurez plusieurs alarmes pour différents jours de la semaine
- **Sons de la nature** : Réveil en douceur avec des sons naturels (oiseaux, forêt, pluie, océan, etc.)
- **Interface Web** : Interface de configuration et de test accessible via le port 8099
- **Intégration WLED** : Compatible avec tous les dispositifs WLED de votre installation

## 📋 Prérequis

- Home Assistant Supervisor
- Au moins un dispositif WLED configuré
- Media player configuré pour la lecture des sons

## 🚀 Installation

1. Ajoutez ce repository à vos add-ons Home Assistant
2. Installez l'add-on "Smart Wake Up Assistant"
3. Configurez l'add-on (voir ci-dessous)
4. Démarrez l'add-on

## ⚙️ Configuration

### Configuration de base

```yaml
log_level: info
wled_entities:
  - light.wled_chambre
  - light.wled_salon
alarms:
  - name: "Réveil Semaine"
    time: "07:00"
    days:
      - lundi
      - mardi
      - mercredi
      - jeudi
      - vendredi
    enabled: true
    sunrise_duration: 30
    sound: "/share/sounds/nature/oiseaux.mp3"
    volume: 40
```

### Options de configuration

| Option | Type | Description |
|--------|------|-------------|
| `log_level` | string | Niveau de log (debug, info, warning, error) |
| `wled_entities` | list | Liste des entités WLED à utiliser |
| `alarms` | list | Liste des alarmes à configurer |

### Configuration d'une alarme

| Option | Type | Description | Valeur par défaut |
|--------|------|-------------|-------------------|
| `name` | string | Nom de l'alarme | - |
| `time` | string | Heure au format HH:MM | - |
| `days` | list | Jours de la semaine (lundi, mardi, etc.) | Tous les jours |
| `enabled` | bool | Activer l'alarme | true |
| `sunrise_duration` | int | Durée du lever de soleil en minutes | 30 |
| `sound` | string | Chemin vers le fichier audio | null |
| `volume` | int | Volume en pourcentage (0-100) | 50 |

## 🎵 Sons de la nature

Placez vos fichiers audio dans le répertoire `/share/sounds/nature/` de Home Assistant. Formats supportés :
- MP3
- WAV
- OGG
- FLAC

### Sons recommandés

- Chant des oiseaux
- Forêt paisible avec ruisseau
- Pluie douce
- Vagues de l'océan
- Rivière qui coule

## 🌐 Interface Web

L'interface Web est accessible sur le port 8099. Elle permet de :
- Visualiser toutes les alarmes configurées
- Tester manuellement le lever/coucher de soleil
- Voir le statut des alarmes

Accès : `http://homeassistant.local:8099`

## 💡 Fonctionnement du lever de soleil

La simulation de lever de soleil se déroule en plusieurs étapes :

1. **Phase 1 (0-50%)** : Transition de l'orange chaud vers le jaune
   - Démarre avec une lumière orange douce (RGB: 255, 100, 0)
   - Augmente progressivement l'intensité du vert

2. **Phase 2 (50-100%)** : Transition du jaune vers le blanc
   - Continue d'augmenter la luminosité
   - Ajoute progressivement le bleu pour atteindre le blanc

La durée totale est configurable pour chaque alarme (recommandé : 20-45 minutes).

## 🔧 Dépannage

### Les lumières WLED ne s'allument pas
- Vérifiez que les entités WLED sont correctement configurées dans Home Assistant
- Vérifiez que les noms des entités dans la configuration correspondent aux entités réelles
- Consultez les logs de l'add-on

### Les sons ne se jouent pas
- Vérifiez que les fichiers audio sont présents dans `/share/sounds/nature/`
- Vérifiez la configuration du media player dans Home Assistant
- Assurez-vous que le chemin vers le fichier audio est correct

### L'alarme ne se déclenche pas
- Vérifiez que l'alarme est activée (`enabled: true`)
- Vérifiez l'heure et les jours configurés
- Consultez les logs pour voir si l'alarme a été planifiée

## 📊 Logs

Pour activer les logs détaillés, configurez le niveau de log à `debug` :

```yaml
log_level: debug
```

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

## 📝 Exemple de configuration complète

```yaml
log_level: info
wled_entities:
  - light.wled_chambre_principale
  - light.wled_lampe_chevet
  - light.wled_bandeau_led

alarms:
  # Réveil pour la semaine
  - name: "Réveil Travail"
    time: "06:30"
    days:
      - lundi
      - mardi
      - mercredi
      - jeudi
      - vendredi
    enabled: true
    sunrise_duration: 30
    sound: "/share/sounds/nature/oiseaux.mp3"
    volume: 35

  # Réveil plus tardif le week-end
  - name: "Réveil Week-end"
    time: "09:00"
    days:
      - samedi
      - dimanche
    enabled: true
    sunrise_duration: 45
    sound: "/share/sounds/nature/foret.mp3"
    volume: 25

  # Alarme pour la sieste
  - name: "Fin de sieste"
    time: "15:00"
    days:
      - samedi
      - dimanche
    enabled: false
    sunrise_duration: 10
    sound: "/share/sounds/nature/riviere.mp3"
    volume: 40
```

## 🔐 Sécurité

Cet add-on nécessite :
- L'accès à l'API Home Assistant
- L'accès au système audio
- Le rôle par défaut Hassio

Aucune donnée n'est envoyée à l'extérieur de votre installation Home Assistant.

## 📜 Licence

MIT License - Voir le fichier LICENSE pour plus de détails.

## ⚡ Version

**Version actuelle** : 1.0.0

## 👨‍💻 Auteur

Créé avec ❤️ pour les amateurs de réveils en douceur.
