// Load photo comments independently of visitor analytics.
if (location.hostname === 'slugs.org.uk' && location.pathname.startsWith('/new/') && window === window.top) {
  const script = document.createElement('script');
  script.src = '/new/assets/photo-comments.js';
  document.head.append(script);
}
(() => {
  if (location.hostname !== 'slugs.org.uk' || !location.pathname.startsWith('/new/') ||
      window !== window.top || navigator.globalPrivacyControl || window.__slugsTraffic) return;
  window.__slugsTraffic = true;
  const q = window._paq = window._paq || [];
  q.push(['setTrackerUrl', 'https://slugs.org.uk/new/metrics/matomo.php']);
  q.push(['setSiteId', '1']);
  q.push(['setRequestMethod', 'POST']);
  q.push(['disableCookies']);
  q.push(['setDoNotTrack', true]);
  q.push(['setCustomUrl', location.origin + location.pathname]);
  if (document.referrer) q.push(['setReferrerUrl', new URL(document.referrer).origin + '/']);
  q.push(['trackPageView']);
  q.push(['enableLinkTracking']);
  const script = document.createElement('script');
  script.async = true;
  script.src = 'https://slugs.org.uk/new/metrics/matomo.js';
  document.head.appendChild(script);
})();
