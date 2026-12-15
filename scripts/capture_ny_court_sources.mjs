// Run with ego-browser nodejs -e and import this file by its absolute file URL.
import { mkdir, writeFile } from 'node:fs/promises';

const output = new URL('../production-data/', import.meta.url);
const courts = 'https://www.nycourts.gov';
const scope = 'Collect public New York court materials';
const sources = new Map([
  ['part-202', `${courts}/rules/part-202-uniform-civil-rules-supreme-court-and-county-court`],
  ['filing', `${courts}/help/family-issues-divorce/filing-uncontested-divorce`],
  ['evidence', `${courts}/guide-new-york-evidence`],
  ['ny-county', `${courts}/courts/new-york-county-supreme-court-civil-term/matrimonial-litigation`],
]);
for (const slip of ['2018-01270', '2019-04453', '2021-02085', '2021-03924', '2021-06430', '2023-03300']) {
  const year = slip.slice(0, 4);
  sources.set(`case-${slip}`, `${courts}/reporter/3dseries/${year}/${slip.replace('-', '_')}.htm`);
}

await mkdir(output, { recursive: true });
const task = await taskSpace(scope);
const page = task.page('p1');
const failures = [];
for (const [name, url] of sources) {
  try {
    await page.goto(url);
    const data = await page.evaluate(() => {
      const content = document.querySelector('main') ?? document.body;
      return {url: location.href, title: document.title, text: content.innerText,
        links: Array.from(content.querySelectorAll('a'), a => [a.innerText, a.href])};
    });
    if (data.url !== url || data.text.length < 400 || /just a moment|access denied/i.test(data.title)) {
      throw new Error('The publisher did not return the expected page');
    }
    if (name === 'evidence') {
      const articles = new Map(data.links.flatMap(([label, href]) => {
        const match = /^([1-9]|1[0-2]): /.exec(label);
        return match && href.startsWith(`${courts}/guide-new-york-evidence/`)
          ? [[`evidence-${match[1]}`, href]] : [];
      }));
      if (articles.size !== 12) throw new Error('Incomplete official evidence index');
      for (const item of articles) sources.set(...item);
    }
    await writeFile(new URL(`browser-ny-${name}.json`, output), JSON.stringify(data));
    console.log(`Captured ${name}`);
  } catch (error) {
    failures.push(name);
    console.error(`${name}: ${error.message}`);
  }
}
console.log(`Capture complete. Failures: ${failures.length}. Browser task space: ${task.spaceId}`);
if (failures.length) process.exitCode = 1;
