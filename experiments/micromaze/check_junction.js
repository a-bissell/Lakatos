// Exercise the standalone geometric viewer for every retained single-site case,
// then check a larger deterministic selection including all small pairs.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const check = require("node:assert/strict");
const page = fs.readFileSync(path.join(__dirname, "junction.html"), "utf8");
const engine = page.split("<script>")[1].split("const $=id=>")[0];
const {policy, run} = vm.runInNewContext(engine + "\n;({policy,run})", Object.create(null));
const evidence = JSON.parse(fs.readFileSync(path.join(__dirname, "theory-results.json")));
let configurations = 0, plays = 0;
function verify(k,h,sites,time,individual){
  const plan = policy(k,h,sites), F = 2*k+h;
  let maximum = 0, strict = true;
  for(let a=k; a<2*k; a++)for(let b=4*k; b<5*k; b++){
    const trace = run(k,h,a,b,plan);
    check.equal(trace.path.length,trace.actions.length+1);
    check.ok(trace.actions.length >= 3*k-a+h);
    if(trace.hit) check.ok(sites.includes(trace.hit.sensor));
    maximum = Math.max(maximum,trace.actions.length);
    strict &&= trace.actions.length === 3*k-a+h;
    plays++;
  }
  check.equal(maximum,F+plan.delay);
  check.equal(strict,plan.exact);
  if(time!==undefined) check.equal(maximum,time);
  if(individual!==undefined) check.equal(strict,individual);
  configurations++;
}
for(const r of evidence.profiles){
  verify(r.k,r.h,[],r.blind,false);
  r.sites.forEach((s,i)=>verify(r.k,r.h,[s],r.limited[i],r.every_start.includes(s)));
}
for(const r of evidence.multisite)verify(r.k,r.h,r.sites,r.limited,r.individual);
for(let k=2;k<=7;k++){
  for(let i=-1;i<5*k;i++)for(let j=i+1;j<=5*k;j++)verify(k,1,[i,j]);
}
for(let k=2;k<=12;k++)for(let h=1;h<=4;h++){
  for(let i=0;i<k;i++) for(let d=1;d<=k;d++){
    verify(k,h,[-h,0,k+i,3*k+d,5*k]);
  }
}
console.log("Checked",plays,"T-junction runs in",configurations,"configurations.");
