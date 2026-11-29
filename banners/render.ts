// usage: bun banners/render.ts [name...]   renders banners/<name>.html at 2x. Header: convert to jpg with ffmpeg -i header.png -q:v 2 header.jpg
const { launchBrowser } = await import(`${process.env.HOME}/.local/share/chrome-control/browser.ts`)

const all = ['header', 'korrit', 'comically-large', 'rrmetrics']
const names = process.argv.length > 2 ? process.argv.slice(2) : all
const server = Bun.serve({ port: 0, fetch: (req) => new Response(Bun.file(import.meta.dir + new URL(req.url).pathname)) })
const browser = await launchBrowser()

for (const name of names) {
  const page = await browser.newPage({ width: 1200, height: name === 'header' ? 718 : 630, deviceScaleFactor: 2 })
  await page.goto(`http://localhost:${server.port}/${name}.html`, { waitUntil: 'networkidle' })
  await page.evaluate('document.fonts.ready.then(() => true)')
  await Bun.write(`${import.meta.dir}/../${name}.png`, await page.screenshot())
}

await browser.close()
server.stop()
