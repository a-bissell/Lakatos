// Run with Node.js to exercise the same offline simulator as the viewer.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname,"micromaze.html"),"utf8");
const engine = html.split("<script>")[1].split("const $=id=>")[0];
const {cases,run} = vm.runInNewContext(engine+"\n;({cases,run})",Object.create(null));
const results = JSON.parse(fs.readFileSync(path.join(__dirname,"results.json"),"utf8"));
const assert = require("node:assert/strict");
let total = 0;
for(const [index,c] of cases.entries()){
  const record = results.examples[index];
  for(const plan of [c.full,c.blind,c.extra,...Object.values(c.placements)].filter(Boolean)){
    let max = 0, exact = true;
    for(const [i,pair] of c.starts.entries()){
      const frames = run(c,plan,i);
      const time = frames.length-1;
      assert.ok(time >= record.full_times[i]);
      exact &&= time === record.full_times[i];
      max = Math.max(max,time);
      if(plan === c.placements[c.site]){
        const ref = record.limited_traces[i];
        assert.equal(frames.slice(0,-1).map(f=>f.a).join(""),ref.actions);
        for(const [j,f] of frames.entries()){
          assert.equal(String(f.pair),String(ref.states[j]));
          assert.equal(f.value,ref.readings[j]);
          assert.equal(f.group.length,ref.counts[j]);
        }
      }
      total++;
    }
    assert.equal(max, plan.time);
    assert.equal(exact, plan.strict);
  }
}
console.log("Verified",total,"viewer replays across",cases.length,"mazes.");
