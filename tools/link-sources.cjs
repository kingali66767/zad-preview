// Read the same committed sources that feed the library and Ask Zad pages.
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { createContext, runInContext } = require('node:vm');

const assets = join(process.argv[2], 'assets');
const context = createContext(Object.create(null), {
  codeGeneration: { strings: false, wasm: false },
});

for (const name of ['content.js', 'library-content.js', 'ask-evidence.js', 'fatwa-sources.js']) {
  runInContext(readFileSync(join(assets, name), 'utf8'), context, { filename: name, timeout: 1000 });
}

const pairs = runInContext(`[
  ...zadContent.sections.flatMap(({ id, items }) =>
    items.flatMap(({ links }) => links.map(([, url]) => [id, url]))
  ),
  ...zadContent.readingPlan.map(([, url]) => ['reading', url]),
  ...Object.values(askEvidence).flatMap(({ sources, localizedSources }) =>
    [...(sources || []), ...Object.values(localizedSources || {}).flat()]
      .map(([, url]) => ['ask', url])
  ),
  ...fatwaSources.map(({ url }) => ['ask', url]),
]`, context, { timeout: 1000 });

const ask = readFileSync(join(assets, 'ask.js'), 'utf8');
const helpLinks = ask.match(/^const referencesForHelp = \[\s*([\s\S]*?)^\];/m);
if (!helpLinks) throw new Error('Could not find the source links used by Ask Zad when further help is needed.');
for (const [, url] of helpLinks[1].matchAll(/,\s*"(https?:\/\/[^"\n]+)"\s*\]/g)) {
  pairs.push(['ask', url]);
}

process.stdout.write(JSON.stringify(pairs));
