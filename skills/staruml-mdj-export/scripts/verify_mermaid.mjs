// Render every Mermaid block in generated Markdown using a local Mermaid/Puppeteer installation.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const modules = process.env.MERMAID_NODE_MODULES;
if (!modules || !process.env.CHROME_BIN || process.argv.length < 3) {
  console.error('Usage: MERMAID_NODE_MODULES=/path/to/node_modules CHROME_BIN=/path/to/chrome node tools/verify_mermaid.mjs OUTPUT_DIR ...');
  process.exit(2);
}
const require = createRequire(path.join(modules, 'package.json'));
const puppeteer = (await import(require.resolve('puppeteer'))).default;
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_BIN,
  headless: true,
  args: process.env.CHROME_NO_SANDBOX === '1' ? ['--no-sandbox', '--disable-setuid-sandbox'] : [],
});
const page = await browser.newPage();
await page.setContent('<html><body></body></html>');
await page.addScriptTag({path: require.resolve('mermaid/dist/mermaid.min.js')});
await page.evaluate(() => mermaid.initialize({startOnLoad: false, securityLevel: 'strict'}));
let total = 0, failures = 0;
try {
  for (const directory of process.argv.slice(2)) {
    const diagramDir = path.join(directory, 'diagrams');
    for (const name of fs.readdirSync(diagramDir).filter(n => n.endsWith('.md')).sort()) {
      const contents = fs.readFileSync(path.join(diagramDir, name), 'utf8');
      for (const match of contents.matchAll(/```mermaid\r?\n([\s\S]*?)\r?\n```/g)) {
        const id = `mermaid_check_${total++}`;
        try {
          const svg = await page.evaluate(async ({id, code}) => (await mermaid.render(id, code)).svg, {id, code: match[1]});
          if (!svg.includes('<svg')) throw new Error('No SVG in render result');
          console.log(`OK ${directory}/${name} ${id}`);
        } catch (error) {
          failures++;
          console.error(`FAIL ${directory}/${name} ${id}: ${error}`);
        }
      }
    }
  }
} finally {
  await browser.close();
}
console.log(`Rendered ${total} Mermaid blocks; ${failures} failures.`);
if (!total || failures) process.exitCode = 1;
