const messages = {
  "Voir Rouleur en 15 secondes": {
    "en": "See Rouleur in 15 seconds",
    "nl": "Bekijk Rouleur in 15 seconden"
  },
  "Lire la transcription": {
    "en": "Read transcript",
    "nl": "Transcript lezen"
  },
  "Sources et crédits": {
    "en": "Sources and credits",
    "nl": "Bronnen en credits"
  },
  "Rouleur en 15 secondes": {
    "en": "Rouleur in 15 seconds",
    "nl": "Rouleur in 15 seconden"
  },
  "Activer le son": {
    "en": "Enable sound",
    "nl": "Geluid aanzetten"
  },
  "Couper le son": {
    "en": "Mute",
    "nl": "Geluid uitzetten"
  },
  "La vidéo n’est pas disponible. Revivez les grandes courses, en pédalant au rythme de l’action.": {
    "en": "The video is unavailable. Relive the great races, pedalling to the rhythm of the action.",
    "nl": "De video is niet beschikbaar. Herbeleef de grote wedstrijden en trap op het ritme van de actie."
  }
};
export const t = value => messages[value]?.[document.documentElement.lang] || value;
