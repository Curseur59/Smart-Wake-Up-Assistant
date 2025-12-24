"""
Utilitaires pour la gestion des sons de la nature
"""
import os
import logging
from typing import List

logger = logging.getLogger(__name__)


# Sons de nature recommandés (à télécharger)
NATURE_SOUNDS = {
    "oiseaux": {
        "name": "Chant des oiseaux",
        "description": "Sons d'oiseaux le matin",
        "url": "https://example.com/birds.mp3"
    },
    "foret": {
        "name": "Forêt paisible",
        "description": "Sons de la forêt avec ruisseau",
        "url": "https://example.com/forest.mp3"
    },
    "pluie": {
        "name": "Pluie douce",
        "description": "Son de pluie relaxante",
        "url": "https://example.com/rain.mp3"
    },
    "ocean": {
        "name": "Vagues de l'océan",
        "description": "Sons de vagues sur la plage",
        "url": "https://example.com/ocean.mp3"
    },
    "riviere": {
        "name": "Rivière qui coule",
        "description": "Son d'une rivière paisible",
        "url": "https://example.com/river.mp3"
    }
}


def get_available_sounds(sound_dir: str = "/share/sounds/nature") -> List[str]:
    """
    Récupère la liste des sons disponibles dans le répertoire
    
    Args:
        sound_dir: Répertoire contenant les fichiers audio
        
    Returns:
        Liste des chemins vers les fichiers audio
    """
    if not os.path.exists(sound_dir):
        logger.warning(f"Répertoire des sons non trouvé: {sound_dir}")
        return []
    
    sounds = []
    for file in os.listdir(sound_dir):
        if file.endswith(('.mp3', '.wav', '.ogg', '.flac')):
            sounds.append(os.path.join(sound_dir, file))
    
    logger.info(f"Sons disponibles trouvés: {len(sounds)}")
    return sounds


def list_recommended_sounds() -> dict:
    """
    Retourne la liste des sons de nature recommandés
    
    Returns:
        Dictionnaire avec les sons recommandés
    """
    return NATURE_SOUNDS
