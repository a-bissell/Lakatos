// Check all embedded policies against a separate one-dimensional cell encoding.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const check = require("node:assert/strict");
const page = fs.readFileSync(path.join(__dirname, "four-detectors.html"), "utf8");
const raw = page.split('<script id="policies" type="application/json">')[1].split("</script>")[0];
const {layouts} = JSON.parse(raw);
const engine = page.split("<script>")[1].split("const $=id=>")[0];
const {compile, replay, step} = vm.runInNewContext(
  engine + "\n;({compile,replay,step})", Object.create(null)
);

const encode = bots => Array.from(bots, ([x,y]) => x + 80*y);
const moves = {R:1,L:-1};
const cells = [10,11,15,52,110];
function target(cell,cmd) {
  if (cmd==="U" && (cell===30 || cell===49)) return cell+80;
  if (cmd==="D" && cell>=80) return cell-80;
  if ((cmd==="L" || cmd==="R") && cell<80)
    return Math.max(0,Math.min(79,cell+moves[cmd]));
  return cell;
}
function advance(pair,cmd) {
  const dest = pair.map(cell=>target(cell,cmd));
  // Adjacent robots may form a moving train. Only a stationary leader blocks it.
  return dest[0]===dest[1] ? pair : dest;
}
const valid = Array.from({length:80},(_,i)=>i).concat(110,129);
let transitions = 0;
for (const a of valid) for (const b of valid) if (a!==b) {
  const xy = [a,b].map(n=>[n%80,Math.floor(n/80)]);
  for (const cmd of "URDL") {
    check.deepEqual(encode(step(xy,cmd)),advance([a,b],cmd));
    transitions++;
  }
}

let plays = 0;
check.equal(layouts.length,32);
for (let mask=0; mask<32; mask++) {
  const row = layouts.find(l=>l.mask===mask);
  check.equal(row.words.length,100);
  check.equal(row.time,mask===31 ? 28 : (mask&12)===12 ? 29 : 30);
  const policy = compile(row), history = new Map();
  let worst = 0;
  for (let x=10; x<=19; x++) for (let y=29; y<=38; y++) {
    const frames = replay(policy,x,y);
    const word = row.words[10*(x-10)+y-29];
    check.equal(frames.length,word.length+1);
    worst = Math.max(worst,word.length);
    let pair = [x,y], prefix = "";
    for (const [t,{bots,cmd,count,bits}] of frames.entries()) {
      check.deepEqual(encode(bots),pair);
      const reading = cells.map((cell,i)=>(mask&(1<<i)) ? Number(pair.includes(cell)) : "–").join("");
      check.equal(bits,reading);
      check.equal(cmd,word[t]||"stop");
      prefix += reading;
      const observed = history.get(prefix)||{cmd,count,visits:0};
      check.equal(cmd,observed.cmd);
      check.equal(count,observed.count);
      observed.visits++;
      history.set(prefix,observed);
      if (cmd==="stop") check.deepEqual(pair,[110,129]);
      else pair = advance(pair,cmd);
    }
    plays++;
  }
  check.equal(worst,row.time);
  for (const {count,visits} of history.values()) check.equal(count,visits);
}
const all = compile(layouts.find(l=>l.mask===31));
const wrong = replay(all,19,30), blanks = replay(all,19,31), early = replay(all,10,31);
check.equal(wrong[1].bits,"00001");
check.equal(wrong[4].count,1);
check.deepEqual(encode(wrong[5].bots),[16,30]);
check.equal(blanks[1].bits,"00000");
check.equal(blanks[3].bits,"00000");
check.equal(blanks[3].count,48);
check.equal(early[0].bits,"10000");
check.equal(early[21].bits,"00010");
console.log("Checked",plays,"runs across 32 subsets and",transitions,"physical transitions.");
