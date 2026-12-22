// Cross-check the self-contained viewer against the independent Python search.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const check = require("node:assert/strict");
const page = fs.readFileSync(path.join(__dirname, "latency.html"), "utf8");
const result = JSON.parse(fs.readFileSync(path.join(__dirname, "latency-results.json"), "utf8"));
const logic = page.slice(page.indexOf("function classify("),page.indexOf("function map("));
const deadlines = vm.runInNewContext(logic+"\n;deadlines",Object.create(null));
for(const p of result.profiles){
  const v=deadlines(p.k,p.g,p.h,p.delay);
  check.deepEqual([v.full,v.instant,v.forward,v.low,v.high],
                  [p.full,p.instant,p.forward,p.best,p.best]);
  check.equal(v.status==="cost",p.best>p.instant);
  if(v.status==="cost"){
    if(v.site===null) check.equal(v.high,v.blind);
    else check.ok(p.sites.includes(v.site));
  }
}
const s=result.separation;
const v=deadlines(s.k,s.g,s.h,s.delay);
check.deepEqual([v.low,v.high,v.site,v.forward],[s.time,s.time,s.sites[0],s.forward]);

let count=0;
for(let k=2;k<=14;k++) for(let g=k;g<=2*k+1;g++){
  for(let h=1;h<=4;h++) for(let d=0;d<=2*k;d++){
    const v=deadlines(k,g,h,d), c=g-k;
    const free=d===0 || k===2 || g+d<=k+2 || g>=2*k ||
              (d===1 && (c>=6 || (k===6 && c===5)));
    check.equal(v.low===v.instant,free);
    check.equal(v.high===v.full,k===2 || g+d<=k+2);
    check.ok(v.instant<=v.low && v.low<=v.high && v.high<=v.forward && v.forward<=v.blind);
    count++;
  }
}
const trace = page.slice(page.indexOf('const word="'),page.indexOf("const fx="));
const {frames,eye,word,alternatives}=JSON.parse(vm.runInNewContext(
  trace+"\n;JSON.stringify({frames:path,eye,word,alternatives})",Object.create(null)));
check.equal(word,"RRRRRRRURURURRULU");
check.equal(frames.length,18);
check.equal(eye.length,frames.length);

// Independent board with cell numbers 0..47 on the rail and x+48 in a stem.
// Both can move together into vacated cells. Equal targets pin both beads.
function step(pair,action){
  const post=pair.map(i=>{
    if(action==="R" && i<47) return i+1;
    if(action==="L" && i>0 && i<48) return i-1;
    if(action==="D" && i>=48) return i-48;
    if(action==="U" && (i===18 || i===29)) return i+48;
    return i;
  });
  return post[0]===post[1] ? pair : post;
}
const bit=pair=>Number(pair.includes(19));
const xy=i=>[i%48,Math.floor(i/48)];
const runs=[];
for(let a=6;a<=11;a++) for(let b=17;b<=22;b++){
  const states=[[a,b]];
  for(const cmd of word) states.push(step(states.at(-1),cmd));
  runs.push({states,bits:states.map(bit).join("")});
}
const actual=runs.find(r=>r.states[0][0]===8 && r.states[0][1]===22);
// At decision t, history ends at sample t-1. Recompute compatibility
// from scratch at each tick, even for worlds with the same current state.
const possible=t=>runs.filter(r=>r.bits.slice(0,t)===actual.bits.slice(0,t));
const signature=(start,state)=>[...start,...state.flat()].join();
for(const [t,frame] of eye.entries()){
  const candidates=possible(t);
  check.deepEqual(frames[t],actual.states[t].map(xy),"trajectory at "+t);
  check.equal(frame.reading,t ? Number(actual.bits[t-1]) : null,"delivered bit at "+t);
  check.deepEqual(frame.worlds.map(w=>signature(w.start,w.state)).sort(),
                  candidates.map(r=>signature(r.states[0],r.states[t].map(xy))).sort(),
                  "compatible starts and joint positions at "+t);
  check.equal(frame.positions.length,2);
  for(const j of [0,1]){
    const counts=new Map();
    for(const r of candidates){
      const cell=r.states[t][j];
      counts.set(cell,(counts.get(cell)||0)+1);
    }
    check.deepEqual(frame.positions[j].map(p=>[p.x,p.y,p.count]).sort(),
                    Array.from(counts,([i,n])=>[...xy(i),n]).sort(),"ghosts at "+t);
  }
}
check.deepEqual(eye.map(f=>f.worlds.length),[36,30,24,...Array(12).fill(18),3,3,3]);

// Test all possible continuations. An action must work for every world.
// Only the *pre-action* sample can split the group at the next decision.
const memo=new Map();
function choices(pairs,left){
  if(!left || pairs.some(([a,b])=>Math.abs(a%48-18)+(a<48?1:0)>left ||
                                 Math.abs(b%48-29)+(b<48?1:0)>left)) return [];
  const key=left+"|"+pairs;
  if(memo.has(key)) return memo.get(key);
  const valid=[..."URDL"].filter(action=>{
    const children=[[],[]];
    for(const pair of pairs) children[bit(pair)].push(step(pair,action));
    // Each observation branch can independently stop once all its worlds finish.
    return children.every(group=>group.every(([a,b])=>a===48+18 && b===48+29) ||
                                 choices(group,left-1).length>0);
  });
  memo.set(key,valid);
  return valid;
}
// Start with one pulse left. Increase the horizon until each forced action has
// its own winning continuation. The value displayed is an absolute deadline.
check.equal(alternatives.length,word.length);
for(let t=0;t<word.length;t++){
  const pairs=possible(t).map(r=>r.states[t]);
  const costs=Array(4).fill(null);
  for(let left=1;costs.includes(null);left++){
    for(const action of choices(pairs,left)) costs["URDL".indexOf(action)]??=t+left;
  }
  check.deepEqual(alternatives[t],costs,"counterfactual deadlines at pulse "+(t+1));
  check.equal(Math.min(...costs),17);
  check.deepEqual(choices(pairs,17-t),[word[t]],"only timely choice at pulse "+(t+1));
}
console.log("PASS",result.profiles.length+1,"audited cases,",count,"map settings,",
            frames.length,"belief frames,",word.length*4,"command deadlines");
