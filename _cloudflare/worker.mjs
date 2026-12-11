const notice = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Website temporarily unavailable</title>
<style>
  :root { color-scheme: light dark; }
  body { margin: 0; font: 1rem/1.6 system-ui, sans-serif; }
  main { max-width: 40rem; margin: 12vh auto 0; padding: 1.5rem; }
  h1 { font-size: clamp(1.65rem, 5vw, 2.5rem); line-height: 1.2; }
</style>
<main>
  <h1>This website is temporarily unavailable.</h1>
  <p>If you know me and are interested in my work, please contact me through an existing connection.</p>
</main>
</html>`;

export default {
  fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "www.mengzhegeng.com") {
      url.hostname = "mengzhegeng.com";
      url.protocol = "https:";
      return Response.redirect(url, 308);
    }

    if (request.cf?.country === "CA") {
      return new Response(request.method === "HEAD" ? null : notice, {
        status: 503,
        headers: {
          "Cache-Control": "no-store, no-transform",
          "Content-Type": "text/html; charset=UTF-8",
        },
      });
    }

    return env.ASSETS.fetch(request);
  },
};
