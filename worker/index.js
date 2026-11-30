// Cloudflare Worker «yak-life-guide»: статичні файли + 301-редирект зі старої адреси workers.dev.
// Старий хост лишається увімкненим, але відповідає постійним редиректом на ту саму сторінку
// основного домену (шлях і query зберігаються). Інші хости (yak-guide.com, preview-URL версій)
// обслуговуються без змін, тож петлі редиректів бути не може.
export const OLD_HOST = 'yak-life-guide.dmitriy-dovgal28.workers.dev';
export const NEW_ORIGIN = 'https://yak-guide.com';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === OLD_HOST) {
      return new Response(null, {
        status: 301,
        headers: {
          Location: NEW_ORIGIN + url.pathname + url.search,
          'Cache-Control': 'public, max-age=86400',
        },
      });
    }
    return env.ASSETS.fetch(request);
  },
};
