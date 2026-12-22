// Replay every geometry, policy mode, shared-site choice and start in the viewer.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const check = require("node:assert/strict");
const page = fs.readFileSync(path.join(__dirname, "two-junctions.html"), "utf8");
const engine = page.split("<script>")[1].split("const $=id=>")[0];
const {geometry, compile, replay} = vm.runInNewContext(
  engine + "\n;({geometry,compile,replay})", Object.create(null)
);

let configurations = 0, plays = 0;
function verify(m, sites, dark = false) {
  const {k,h,g,P,Q} = m, plan = compile(m,sites);
  const single = sites.length===1 && sites[0]===P;
  const history = new Map();
  let maximum = 0;
  for (let r=k+1; r<=2*k; r++) for (let s=k+1; s<=2*k; s++) {
    const frames = replay(m,plan,P-r,Q-s);
    const turns = new Set([r]);
    // B distances producing the same first-junction evidence as s.
    if (single && s<g) {
      for (let d=k+1; d<=2*k; d++) if (d<g) turns.add(d);
    } else {
      turns.add(s);
    }
    const expected = sites.length ? Math.max(...turns)+turns.size+h-1 : 3*k+h-1;
    check.equal(frames.length-1,expected);
    maximum = Math.max(maximum,expected);
    if (r===2*k && s===k+1) check.equal(expected,plan.horizon);
    if (dark) check.equal(frames[0].bit,"0".repeat(sites.length));

    // Reconstruct physical positions and anonymous readings independently.
    const xy = [[P-r,0],[Q-s,0]];
    let prefix = "";
    for (const [t,{bots,bit,cmd,count}] of frames.entries()) {
      check.equal(bots.join(),xy.join());
      const reading = sites.map(z=>Number(xy.some(([x,y])=>y===0 && x===z))).join("") || "–";
      check.equal(bit,reading);
      prefix += reading;

      // Equal pre-action histories must prescribe the same command, including stop.
      const observed = history.get(prefix) || {cmd,count,visits:0};
      check.equal(cmd,observed.cmd);
      check.equal(count,observed.count);
      observed.visits++;
      history.set(prefix,observed);
      if (t===expected) {
        check.equal(cmd,"stop");
        check.equal(xy.join(),[P,h,Q,h].join());
        continue;
      }
      check.ok(cmd==="R" || cmd==="U");
      for (const robot of xy) {
        const [x,y] = robot;
        if (cmd==="R" && y===0 && x<m.end) robot[0]++;
        if (cmd==="U" && (x===P || x===Q) && y<h) robot[1]++;
      }
      check.notEqual(xy[0].join(),xy[1].join());
    }
    plays++;
  }
  for (const {count,visits} of history.values()) check.equal(count,visits);
  check.equal(maximum,plan.horizon);
  const delay = single ? Math.min(k-2,Math.max(0,g-k-2)) : 0;
  check.equal(maximum,sites.length ? 2*k+h+1+delay : 3*k+h-1);
  configurations++;
}

for (let k=2; k<=9; k++) for (let h=1; h<=4; h++) for (let g=k; g<=3*k; g++) {
  const m = geometry(k,h,g), {P,Q} = m;
  check.equal(P,3*k);
  check.equal(Q,P+g);
  check.equal(m.end,6*k+g);
  verify(m,[]);
  verify(m,[P,Q]);
  verify(m,[P]);
  // At g=k the dark preset coincides with one of the shared choices.
  verify(m,g===k ? [P] : [P-k,Q-k],true);
  for (let z=Q-k-2; z<P; z++) verify(m,[z]);
}
console.log("Checked",plays,"two-junction runs in",configurations,"configurations.");
