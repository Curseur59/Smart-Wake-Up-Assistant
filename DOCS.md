# Guide d'installation et d'utilisation

## Installation rapide

### 1. Préparation des fichiers

Assurez-vous d'avoir tous les fichiers de l'add-on dans un dossier structuré comme suit :

```
smart_wakeup/
├── config.json
├── Dockerfile
├── run.sh
├── requirements.txt
├── README.md
├── CHANGELOG.md
├── app/
│   ├── main.py
│   └── sounds.py
└── data/
    └── options.json (exemple)
```

### 2. Installation dans Home Assistant

#### Option A : Via le dépôt local

1. Copiez le dossier complet dans `/addons/smart_wakeup/` de votre installation Home Assistant
2. Redémarrez le Supervisor
3. L'add-on apparaîtra dans le store local

#### Option B : Via GitHub (recommandé)

1. Créez un dépôt GitHub et poussez ces fichiers
2. Dans Home Assistant, allez dans **Supervisor** → **Add-on Store** → **⋮** → **Repositories**
3. Ajoutez l'URL de votre dépôt GitHub
4. L'add-on apparaîtra dans le store

### 3. Configuration initiale

1. Installez l'add-on depuis le store
2. Ne démarrez pas encore l'add-on
3. Allez dans l'onglet **Configuration**
4. Configurez vos paramètres (voir exemple ci-dessous)
5. Sauvegardez la configuration
6. Démarrez l'add-on

## Configuration détaillée

### Étape 1 : Identifier vos entités WLED

Dans Home Assistant, allez dans **Paramètres** → **Appareils & Services** → **Entités**

Filtrez par "wled" et notez les entity_id (ex: `light.wled_chambre`)

### Étape 2 : Préparer vos sons

1. Téléchargez des sons de nature (sites recommandés : freesound.org, zapsplat.com)
2. Convertissez-les en MP3 si nécessaire
3. Placez-les dans `/share/sounds/nature/` sur votre Home Assistant

Exemple de structure :
```
/share/sounds/nature/
├── oiseaux.mp3
├── foret.mp3
├── pluie.mp3
├── ocean.mp3
└── riviere.mp3
```

### Étape 3 : Configurer l'add-on

Exemple de configuration pour la semaine de travail :

```yaml
log_level: info

# Vos dispositifs WLED
wled_entities:
  - light.wled_chambre
  - light.wled_bandeau

# Vos alarmes
alarms:
  # Réveil en semaine
  - name: "Réveil Travail"
    time: "06:45"
    days:
      - lundi
      - mardi
      - mercredi
      - jeudi
      - vendredi
    enabled: true
    sunrise_duration: 25  # 25 minutes de lever de soleil
    sound: "/share/sounds/nature/oiseaux.mp3"
    volume: 40  # 40% du volume maximum

  # Réveil week-end plus doux
  - name: "Réveil Détente"
    time: "08:30"
    days:
      - samedi
      - dimanche
    enabled: true
    sunrise_duration: 45  # Plus long le week-end
    sound: "/share/sounds/nature/foret.mp3"
    volume: 30  # Plus doux
```

## Utilisation

### Démarrage de l'add-on

1. Sauvegardez votre configuration
2. Cliquez sur **Démarrer**
3. Attendez quelques secondes
4. Vérifiez les logs pour confirmer le démarrage

### Interface Web

Accédez à l'interface via : `http://homeassistant.local:8099`

Vous pouvez :
- Voir toutes vos alarmes configurées
- Tester le lever de soleil (version courte de 5 min)
- Tester le coucher de soleil (version courte de 5 min)

### Tests manuels

#### Tester le lever de soleil

1. Ouvrez l'interface Web
2. Cliquez sur **🌄 Tester lever de soleil**
3. Les lumières WLED s'allumeront progressivement pendant 5 minutes

#### Tester le coucher de soleil

1. Ouvrez l'interface Web
2. Cliquez sur **🌇 Tester coucher de soleil**
3. Les lumières WLED s'éteindront progressivement pendant 5 minutes

## Personnalisation avancée

### Modifier le media player

Par défaut, l'add-on utilise `media_player.speaker`. Pour changer :

1. Identifiez votre media player dans Home Assistant
2. Modifiez le fichier [app/main.py](app/main.py#L142-L154)
3. Remplacez `media_player.speaker` par votre entité

### Ajouter des scénarios personnalisés

Vous pouvez créer des alarmes pour différentes situations :

```yaml
alarms:
  # Réveil doux pour le week-end
  - name: "Dimanche zen"
    time: "10:00"
    days: [dimanche]
    enabled: true
    sunrise_duration: 60  # 1 heure de transition
    sound: "/share/sounds/nature/riviere.mp3"
    volume: 20

  # Alarme courte pour la sieste
  - name: "Fin de sieste"
    time: "15:30"
    days: [samedi, dimanche]
    enabled: false  # À activer manuellement
    sunrise_duration: 5
    sound: "/share/sounds/nature/oiseaux.mp3"
    volume: 50

  # Coucher progressif
  - name: "Heure du coucher"
    time: "22:00"
    days: [lundi, mardi, mercredi, jeudi, vendredi]
    enabled: true
    sunrise_duration: 30  # Utiliser pour le coucher
    sound: "/share/sounds/nature/pluie.mp3"
    volume: 25
```

### Intégration avec des automatisations Home Assistant

Vous pouvez déclencher des actions supplémentaires via Home Assistant :

```yaml
automation:
  - alias: "Actions après réveil"
    trigger:
      - platform: time
        at: "07:00"
    condition:
      - condition: time
        weekday:
          - mon
          - tue
          - wed
          - thu
          - fri
    action:
      # Attendre que le lever de soleil soit terminé (30 min)
      - delay: "00:30:00"
      # Puis ouvrir les volets
      - service: cover.open_cover
        target:
          entity_id: cover.volet_chambre
      # Activer le chauffage
      - service: climate.set_temperature
        target:
          entity_id: climate.chambre
        data:
          temperature: 20
```

## Maintenance

### Mise à jour des sons

Pour changer un son :
1. Remplacez le fichier dans `/share/sounds/nature/`
2. Redémarrez l'add-on (ou laissez-le tourner, changement pris en compte à la prochaine alarme)

### Modifier les horaires

1. Allez dans la configuration de l'add-on
2. Modifiez les heures des alarmes
3. Sauvegardez
4. Redémarrez l'add-on pour appliquer les changements

### Désactiver temporairement une alarme

Changez `enabled: true` en `enabled: false` dans la configuration.

## Dépannage courant

### Les lumières clignotent au lieu de progresser

**Cause** : Transition trop rapide ou conflits avec d'autres automatisations

**Solution** : 
- Augmentez la durée du lever de soleil
- Vérifiez qu'aucune autre automatisation ne contrôle les mêmes lumières

### Le son ne se joue pas

**Cause** : Media player non configuré ou fichier introuvable

**Solution** :
- Vérifiez que le fichier existe dans `/share/sounds/nature/`
- Vérifiez que le media player est disponible
- Testez manuellement la lecture du son dans Home Assistant

### L'alarme ne se déclenche pas à l'heure

**Cause** : Fuseau horaire incorrect

**Solution** :
- Vérifiez le fuseau horaire de Home Assistant
- Consultez les logs de l'add-on pour voir si l'alarme est planifiée
- Activez le log_level: debug pour plus de détails

## Support

Pour toute question ou problème :
1. Consultez les logs de l'add-on
2. Vérifiez la section Dépannage du README
3. Activez le mode debug pour plus d'informations

Bon réveil ! 🌅
