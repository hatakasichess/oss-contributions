// Score the same answers with and without extra line breaks using promptfoo's METEOR code.
// Usage: node meteor_whitespace.mjs PATH_TO/src/assertions/meteor.ts
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const { handleMeteorAssertion } = await import(pathToFileURL(resolve(process.argv[2])).href);

const cases = [
  ['Paris', 'Paris'],
  ['Paris\n', 'Paris'],
  ['Paris', 'Paris\n'],
  ['The cat sat on the mat', 'The cat sat on the mat'],
  ['The cat sat on the mat\n', 'The cat sat on the mat'],
  ['', 'Paris'],
];

for (const [output, reference] of cases) {
  let result;
  try {
    const { pass, score } = await handleMeteorAssertion({
      assertion: { type: 'meteor' },
      inverse: false,
      outputString: output,
      renderedValue: reference,
    });
    result = `${pass ? 'pass' : 'fail'} ${score.toFixed(4)}`;
  } catch (error) {
    result = `error: ${error.message}`;
  }
  console.log(`${JSON.stringify(output)} vs ${JSON.stringify(reference)}: ${result}`);
}
