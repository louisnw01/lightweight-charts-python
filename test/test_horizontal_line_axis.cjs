const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { runInNewContext } = require('node:vm');

const bundle = readFileSync(
    process.argv[2] || 'lightweight_charts/js/bundle.js', 'utf8');
const Lib = runInNewContext(bundle + '; Lib;', {
    LightweightCharts: { LineStyle: { Solid: 0 } },
    window: {},
    document: { getElementById: () => null, createElement: () => ({}) },
});

for (const [options, expected] of [
    [{ axisLabelVisible: false }, false],
    [{ axisLabelVisible: true }, true],
    [{}, true],
]) {
    const line = new Lib.HorizontalLine({ price: 50 }, options);
    const axis = line.priceAxisViews()[0];
    assert.equal(axis.visible(), expected);
    assert.equal(axis.tickVisible(), expected);
    assert.equal(line.paneViews().length, 1, 'the horizontal line stays visible');
}
