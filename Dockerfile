ARG BUILD_FROM
FROM $BUILD_FROM

# Installer les dépendances système
RUN apk add --no-cache \
    python3 \
    py3-pip \
    py3-requests \
    py3-yaml \
    ffmpeg \
    alsa-utils \
    pulseaudio

# Créer le répertoire de travail
WORKDIR /app

# Copier les fichiers requirements
COPY requirements.txt .

# Installer les dépendances Python
RUN pip3 install --no-cache-dir -r requirements.txt

# Copier les fichiers de l'application
COPY run.sh /
COPY app/ /app/

# Créer les répertoires nécessaires
RUN mkdir -p /data/sounds /share/sounds

# Rendre le script exécutable
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
