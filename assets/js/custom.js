/**
* Keith Tachibana's small additions to the Folio template.
* Loaded after assets/js/main.js.
*/
(function() {
  "use strict";

  /**
   * Keep the footer copyright year current
   */
  document.querySelectorAll('#copyright-year').forEach(el => {
    el.textContent = new Date().getFullYear();
  });

  /**
   * Hero parallax video background
   * - Loads the video only when motion is OK and the visitor isn't saving data;
   *   otherwise the poster image stays as a still background.
   * - Picks a smaller file on narrow screens, WebM first with an MP4 fallback.
   * - Pauses the video while the hero is off screen.
   * - Moves the background slower than the page, and drifts/fades the hero text.
   */
  const hero = document.querySelector('#hero');
  const media = hero && hero.querySelector('.hero-media');
  const video = media && media.querySelector('.hero-video');
  const content = hero && hero.querySelector('.hero-content');
  if (!hero || !media) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const saveData = navigator.connection && navigator.connection.saveData;
  let heroVisible = true;

  function loadVideo() {
    if (!video || video.dataset.loaded) return;
    const base = window.matchMedia('(max-width: 768px)').matches ?
      video.dataset.srcMobile : video.dataset.srcDesktop;
    [['webm', 'video/webm'], ['mp4', 'video/mp4']].forEach(([ext, type]) => {
      const source = document.createElement('source');
      source.src = `${base}.${ext}`;
      source.type = type;
      video.appendChild(source);
    });
    video.dataset.loaded = 'true';
    video.muted = true; // required for autoplay on iOS/Chrome
    video.defaultMuted = true; // keeps the muted state even when load() resets the video
    video.setAttribute('muted', '');
    video.setAttribute('playsinline', '');
    video.autoplay = true; // lets the browser start it on its own, even if play() fails
    video.addEventListener('playing', () => video.classList.add('is-playing'), { once: true });
    video.load();
    playVideo();
  }

  function playVideo() {
    if (!video || !video.dataset.loaded || reduceMotion.matches || !heroVisible) return;
    const p = video.play();
    if (p && p.catch) p.catch(err => console.warn('Hero video play() failed:', err.name, err.message));
  }

  if (video && !reduceMotion.matches && !saveData) loadVideo();

  if (video && 'IntersectionObserver' in window) {
    new IntersectionObserver(entries => {
      heroVisible = entries[0].isIntersecting;
      heroVisible ? playVideo() : video.pause();
    }).observe(hero);
  }

  let ticking = false;
  function updateParallax() {
    ticking = false;
    if (reduceMotion.matches) return;
    const h = hero.offsetHeight;
    const y = Math.min(Math.max(window.scrollY, 0), h);
    media.style.transform = `translate3d(0, ${(y * 0.45).toFixed(1)}px, 0)`;
    if (content) {
      content.style.transform = `translate3d(0, ${(y * 0.2).toFixed(1)}px, 0)`;
      content.style.opacity = Math.max(0, 1 - y / (h * 0.75)).toFixed(3);
    }
  }
  function onScroll() {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateParallax);
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  updateParallax();

  // React if the visitor turns reduced motion on or off while the page is open
  reduceMotion.addEventListener && reduceMotion.addEventListener('change', () => {
    if (reduceMotion.matches) {
      if (video) video.pause();
      media.style.transform = '';
      if (content) { content.style.transform = ''; content.style.opacity = ''; }
    } else {
      saveData || loadVideo();
      playVideo();
      updateParallax();
    }
  });

})();
