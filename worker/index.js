// Cloudflare Worker «yak-life-guide»: статичні файли + канонізація адрес постійними (301) редиректами.
// - стара адреса workers.dev і www → основний домен (шлях і query зберігаються);
// - http → https;
// - нормалізацію слеша й /index.html, яку робить Assets (html_handling) тимчасовим 307, перетворюємо на 301.
// Preview-URL версій (*.workers.dev з іншим ім'ям) обслуговуються без змін, тож петлі редиректів бути не може.
const OLD_HOST = 'yak-life-guide.dmitriy-dovgal28.workers.dev';
const NEW_ORIGIN = 'https://yak-guide.com';
const MAIN_HOST = new URL(NEW_ORIGIN).hostname;
const ALIAS_HOSTS = new Set([OLD_HOST, 'www.' + MAIN_HOST]);

// Видалені сторінки, які мали переходи з пошуку → найближча за змістом чинна сторінка.
const MOVED = new Map([
  ['/blog/onovlennia-danykh-u-tck', '/i/military-registration/'],
]);

const redirect = (location) => new Response(null, {
  status: 301,
  headers: { Location: location, 'Cache-Control': 'public, max-age=86400' },
});

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (ALIAS_HOSTS.has(url.hostname)) return redirect(NEW_ORIGIN + url.pathname + url.search);
    if (url.hostname === MAIN_HOST && url.protocol === 'http:') return redirect(NEW_ORIGIN + url.pathname + url.search);

    const moved = MOVED.get(url.pathname.replace(/\/(index\.html)?$/, ''));
    if (moved) return redirect(NEW_ORIGIN + moved + url.search);

    const res = await env.ASSETS.fetch(request);
    if (res.status === 307 || res.status === 308) {
      const loc = res.headers.get('Location');
      if (loc) return redirect(new URL(loc, url).toString());
    }
    const cc = cacheControl(url);
    if (cc && (res.status === 200 || res.status === 304)) {
      const out = new Response(res.body, res);
      out.headers.set('Cache-Control', cc);
      return out;
    }
    return res;
  },
};

// Кешування в браузері. HTML лишається як є (max-age=0, must-revalidate), щоб оновлення сторінок бачили одразу.
// CSS/JS з ?v=<хеш> (версію ставить збірка) — на рік: нова версія файлу має нову адресу.
function cacheControl(url) {
  const ext = (url.pathname.match(/\.([a-z0-9]+)$/i) || [])[1]?.toLowerCase();
  if (!ext || ext === 'html') return null;
  if ((ext === 'css' || ext === 'js') && url.searchParams.has('v')) return 'public, max-age=31536000, immutable';
  if (['png', 'jpg', 'jpeg', 'webp', 'svg', 'ico', 'woff2', 'webmanifest'].includes(ext)) return 'public, max-age=604800';
  if (['css', 'js', 'json'].includes(ext)) return 'public, max-age=3600';
  return null;   // sitemap.xml, robots.txt тощо — без змін
}
