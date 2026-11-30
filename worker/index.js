// Cloudflare Worker «yak-life-guide»: статичні файли + канонізація адрес постійними (301) редиректами.
// - стара адреса workers.dev і www → основний домен (шлях і query зберігаються);
// - http → https;
// - нормалізацію слеша й /index.html, яку робить Assets (html_handling) тимчасовим 307, перетворюємо на 301.
// Preview-URL версій (*.workers.dev з іншим ім'ям) обслуговуються без змін, тож петлі редиректів бути не може.
export const OLD_HOST = 'yak-life-guide.dmitriy-dovgal28.workers.dev';
export const NEW_ORIGIN = 'https://yak-guide.com';
const MAIN_HOST = new URL(NEW_ORIGIN).hostname;
const ALIAS_HOSTS = new Set([OLD_HOST, 'www.' + MAIN_HOST]);

const redirect = (location) => new Response(null, {
  status: 301,
  headers: { Location: location, 'Cache-Control': 'public, max-age=86400' },
});

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (ALIAS_HOSTS.has(url.hostname)) return redirect(NEW_ORIGIN + url.pathname + url.search);
    if (url.hostname === MAIN_HOST && url.protocol === 'http:') return redirect(NEW_ORIGIN + url.pathname + url.search);

    const res = await env.ASSETS.fetch(request);
    if (res.status === 307 || res.status === 308) {
      const loc = res.headers.get('Location');
      if (loc) return redirect(new URL(loc, url).toString());
    }
    return res;
  },
};
