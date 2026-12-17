const { HwutRunner } = require('./hwut_runner.js');
const a = () => { console.log("line 1");
                  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 2000);
                  console.log("line 2"); };
new HwutRunner({ argv: process.argv.slice(1), title: "probe;", choice_map: { 'a': a } }).run();
