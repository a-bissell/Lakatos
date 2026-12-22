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
const frames = vm.runInNewContext(trace+"\n;path.map(s=>s.flat().join())",Object.create(null));
check.equal(frames.length,18);
check.deepEqual(Array.from(frames.slice(13)),["18,0,29,1","19,0,29,1","19,0,29,1","18,0,29,1","18,1,29,1"]);
console.log("PASS",result.profiles.length+1,"audited cases,",count,"map settings,",frames.length,"frames");
