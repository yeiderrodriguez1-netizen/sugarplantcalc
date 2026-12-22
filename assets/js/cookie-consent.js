(function () {
  var GA_ID = 'G-3X0KJSK4XP';
  var STORAGE_KEY = 'spc_cookie_consent';
  var banner = document.getElementById('cookieBanner');
  var acceptBtn = document.getElementById('cookieAccept');
  var rejectBtn = document.getElementById('cookieReject');
  var prefLinks = document.querySelectorAll('.js-cookie-prefs');

  function loadGA() {
    if (window.__spcGaLoaded) return;
    window.__spcGaLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    gtag('config', GA_ID);
  }

  var editando = false;
  function showBanner() {
    if (!banner) return;
    banner.hidden = false;
    requestAnimationFrame(function () { banner.classList.add('show'); });
  }
  function hideBanner() {
    if (!banner) return;
    editando = false;
    banner.classList.remove('show');
    setTimeout(function () { if (!banner.classList.contains('show')) banner.hidden = true; }, 350);
  }

  function applyConsent(value) {
    try { localStorage.setItem(STORAGE_KEY, value); } catch (e) {}
    if (value === 'granted') { window['ga-disable-' + GA_ID] = false; loadGA(); } else stopGA();
  }

  // Al retirar el permiso la medicion se detiene en esta pagina y en las demas abiertas.
  function stopGA() {
    window['ga-disable-' + GA_ID] = true;
    document.cookie.split(';').forEach(function (c) {
      var k = c.split('=')[0].trim();
      if (!/^_ga/.test(k)) return;
      var h = location.hostname.replace(/^www\./, ''), fin = '=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
      document.cookie = k + fin; document.cookie = k + fin + ';domain=.' + h;
    });
  }
  window.addEventListener('storage', function (e) {
    if (e.key !== STORAGE_KEY) return;
    // La decision tomada en otra pestana cierra aqui el aviso inicial, no uno que el usuario abrio.
    if ((e.newValue === 'granted' || e.newValue === 'denied') && !editando) hideBanner();
    if (e.newValue === 'denied') stopGA();
    else if (e.newValue === 'granted') { window['ga-disable-' + GA_ID] = false; loadGA(); }
  });

  var stored;
  try { stored = localStorage.getItem(STORAGE_KEY); } catch (e) { stored = null; }

  if (stored === 'granted') {
    loadGA();
  } else if (stored !== 'denied') {
    showBanner();
  }

  if (acceptBtn) acceptBtn.addEventListener('click', function () { applyConsent('granted'); hideBanner(); });
  if (rejectBtn) rejectBtn.addEventListener('click', function () { applyConsent('denied'); hideBanner(); });

  prefLinks.forEach(function (link) {
    link.addEventListener('click', function (e) { e.preventDefault(); editando = true; showBanner(); });
  });
})();