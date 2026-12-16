// Canonical reference files. The verifier checks the bytes before importing a file.
export const adapters = [];

function library(project, pkg, binding) {
  return (id, expression, mode0 = 'true', mode1 = 'false') => {
    const files = [mode0, mode1].map(value =>
      `import ${binding} from "${pkg}";\n\nexport async function transform(x) {\n  return ${expression.replace('@', value)};\n}\n`
    );
    adapters.push({ id, project, pkg, files });
  };
}

const csv = library('Papa Parse', 'papaparse', 'Papa');
csv('C07', 'Papa.parse(x, { delimiter: ",", header: @ }).data');
csv('C08', 'Papa.parse(x, { delimiter: ",", dynamicTyping: @ }).data');
csv('C09', 'Papa.parse(x, { delimiter: ",", comments: @ }).data', '"#"');
csv('C10', 'Papa.parse(x, { delimiter: ",", skipEmptyLines: @ }).data');

const format = library('Prettier', 'prettier', 'prettier');
format('C11', 'prettier.format(x, { parser: "babel", semi: @ })');
format('C12', 'prettier.format(x, { parser: "babel", bracketSpacing: @ })');
format('C13', 'prettier.format(x, { parser: "babel", arrowParens: @ })', '"always"', '"avoid"');
format('C14', 'prettier.format(x, { parser: "babel", printWidth: 20, trailingComma: @ })', '"all"', '"none"');

const yaml = library('js-yaml', 'js-yaml', 'yaml');
yaml('C15', 'yaml.dump(Object.fromEntries(x), { sortKeys: @ })');
yaml('C16', 'yaml.dump(x, { lineWidth: @ })', '18', '-1');
yaml('C17', 'yaml.dump([x, x], { noRefs: @ })');
yaml('C18', 'yaml.dump(x, { forceQuotes: @ })');

const markdown = library('markdown-it', 'markdown-it', 'MarkdownIt');
markdown('C19', 'new MarkdownIt({ breaks: @ }).render(x)');
markdown('C20', 'new MarkdownIt({ linkify: @ }).render(x)');
markdown('C21', 'new MarkdownIt({ typographer: @ }).render(x)');
markdown('C22', 'new MarkdownIt({ xhtmlOut: @ }).render(x)');

const qs = library('qs', 'qs', 'qs');
qs('C23', 'qs.stringify(x, { arrayFormat: @ })', '"repeat"', '"indices"');
qs('C24', 'qs.stringify(x, { allowDots: @ })');
qs('C25', 'qs.stringify(x, { skipNulls: @ })');
qs('C26', 'qs.stringify(x, { strictNullHandling: @ })');

const args = library('yargs-parser', 'yargs-parser', 'parse');
args('C27', 'parse(x, { configuration: { "camel-case-expansion": @ } })');
args('C28', 'parse(x, { configuration: { "dot-notation": @ } })');
args('C29', 'parse(x, { configuration: { "parse-numbers": @ } })');
args('C30', 'parse(x, { configuration: { "camel-case-expansion": false, "boolean-negation": @ } })');

const semver = library('node-semver', 'semver', 'semver');
semver('C31', 'semver.coerce(x, { rtl: @ })?.version ?? null');
semver('C32', 'semver.coerce(x, { includePrerelease: @ })?.version ?? null');
semver('C33', 'semver.@(x[0], x[1])', 'compareBuild', 'compare');
semver('C34', 'semver.satisfies(x[0], x[1], { includePrerelease: @ })');
