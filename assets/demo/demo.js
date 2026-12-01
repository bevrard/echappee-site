import { t } from './i18n.js';
import { demoMedia } from './media.js?v=demo-v2';

const host = document.getElementById('rouleur-demo');
if (host && demoMedia) {
  const media = { ...demoMedia };
  for (const key of ['video', 'poster', 'captions', 'creditsUrl']) {
    if (media[key]) media[key] = new URL('/' + media[key].replace(/^\//, ''), location.origin).href;
  }
  const preview = document.createElement('button');
  preview.type = 'button';
  preview.className = 'preview';
  const poster = document.createElement('img');
  Object.assign(poster, { src: media.poster, alt: '', width: 640, height: 360, loading: 'lazy' });
  const label = document.createElement('span');
  label.textContent = t('Voir Rouleur en 15 secondes');
  preview.append(poster, label);
  const details = document.createElement('details');
  const summary = document.createElement('summary');
  summary.textContent = t('Lire la transcription');
  const transcript = document.createElement('p');
  transcript.textContent = media.transcript;
  details.append(summary, transcript);
  const credits = document.createElement('p');
  credits.className = 'credits';
  credits.textContent = media.credits;
  host.append(preview, details, credits);
  if (media.creditsUrl) {
    const source = document.createElement('a');
    source.href = media.creditsUrl;
    source.textContent = t('Sources et crédits');
    host.append(source);
  }
  host.closest('section').hidden = false;

  preview.addEventListener('click', () => {
    const video = document.createElement('video');
    Object.assign(video, { controls: true, playsInline: true, muted: true, defaultMuted: true, preload: 'none', poster: media.poster });
    video.setAttribute('aria-label', t('Rouleur en 15 secondes'));
    const track = document.createElement('track');
    Object.assign(track, { kind: 'captions', src: media.captions, srclang: 'fr', label: 'Français' });
    video.append(track);
    const sound = document.createElement('button');
    sound.type = 'button';
    sound.textContent = t('Activer le son');
    sound.addEventListener('click', () => { video.muted = !video.muted; });
    video.addEventListener('volumechange', () => { sound.textContent = video.muted ? t('Activer le son') : t('Couper le son'); });
    const stop = () => { video.pause(); video.muted = true; };
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    window.addEventListener('pagehide', stop);
    video.addEventListener('error', () => {
      stop();
      const fallback = document.createElement('p');
      fallback.setAttribute('role', 'status');
      fallback.textContent = t('La vidéo n’est pas disponible. Revivez les grandes courses, en pédalant au rythme de l’action.');
      video.replaceWith(fallback);
      sound.remove();
    }, { once: true });
    video.src = media.video;
    preview.replaceWith(video, sound);
    video.focus();
    // Le clic sur l’aperçu est une demande explicite de lecture, toujours muette.
    video.play().catch(() => { /* Les commandes natives restent disponibles. */ });
  }, { once: true });
}
