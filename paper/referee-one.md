# Independent referee report on Four-clique gains under triangle-constrained switches

**Verdict.** The two theorems, their absolute versions, and the fixed-parameter NP-completeness claim are correct. I recommend a minor clarification in the reduction. I checked the manuscript directly and used the independent enumeration below. I did not assess priority.

## Theorem 1

Each three-terminal subset misses an edge in each state because it contains an edge of each perfect matching. Consequently no clique on three or more terminals contributes. On the remaining changed cliques the signed count of contained matching pairs gives the stated score, including cancellation for masks of size three and four. The optional edges 03 and 12 have no effect. Mask 5 on the exempt vertices scores one against itself and against each of 7 and 13. The latter two score one against each other and zero against themselves.

I checked the upper bound by considering the distances the codes must supply outside the exempt set.

* With two positive masks no distance is required. Opposite signs cannot gain and sum to zero. With two negatives the only nontrivial requirement is distance two between 3 and 12, which holds.
* A neutral scoring positively against a positive contains at least three terminals, so it has code 00 or 11. Either is distance one from 01. For a negative against a neutral at distance zero the neutral contains that negative, forcing score minus one. All other distances suffice for this case.
* A neutral pair must supply distance two precisely when its intersection is a positive pair. Each neutral must extend the pair by a different single terminal, giving exactly the two pairs identified in the draft.

For an exempt endpoint the credit sum is two and the charge sum at least minus one. Positive scores exclude any negative endpoint. Thus the argument works even if the reserved vertices have negative sign. Summing uses the original degrees, since edges incident to the exempt set remain in the sum. Interchanging 1 and 2 preserves both optional edges and reverses both scores on relabeled attachments. No fixed terminal degrees across attachments are needed.

## Complexity

Reinsertion into the cut puts at most floor(degree/2) additional edges on one side. For maximum degree at most three this gives the lower bound max(0, f(H) − t) on residual frustration. While frustration is positive, deleting an endpoint of an uncut edge realizes a decrease of exactly one. Further deletions preserve bipartiteness. This proves the cut formula for subcubic graphs, and regularity transfers it to the switch objective for cubic graphs.

[Alimonti and Kann, p. 133](https://par.cse.nsysu.edu.tw/resource/paper/2016/160607/Some%20APX-completeness%20results%20for%20cubic%20graphs.pdf#page=11) explicitly extend hardness to cubic graphs after the maximum-degree-three construction. Cite this paragraph specifically. A verifier reads four bits per vertex and sums local scores. For nonempty cubic inputs, t+1 disjoint copies have more than t vertices and additive MaxCut. The cap is at least the target. A no instance achieves at most (t+1)(L−1)+t = (t+1)L−1. Copying is polynomial for fixed t. Connectivity is unrestricted.

**Minor edit.** Specify “nonempty cubic MaxCut instance” in the reduction. If the empty graph is considered cubic, it is a yes instance at L=0 but has no feasible attachment for positive t even after copying. Excluding this trivial source instance preserves hardness.

## Theorem 2

Cutting the positive subgraph after exemption is valid because additional cut edges only help. The negative vertices are isolated in this subgraph. Neutral gains admit the bipartition from the first bit. Completing the graph as stated can only increase minimum uncut edges, by pointwise comparison on each cut. For the balanced cut one can place the larger part on the side of size ceil(h/2) and the smaller on the other side. In the oversized case the forward difference ceil(x/2)−a is nonpositive throughout the required range. This proves the bound including empty parts.

The exemption exchange is valid because on the common residual vertex set the displaced clique vertex sees every nonisolate. Returning an isolate costs zero. Repeating leaves the balanced join and the isolates, with every edge of the original construction positive. I independently expanded the expression to (2sp−2p−3p²+ε(s−p)−ε(s))/4. The upper and lower errors of 1/4 and 1/3 force nearest-integer rounding, including s=0 and s=1. Relabeling permits normalization of the four-clique sign because the proof afterward uses only the absolute triangle change.

## Reproducible independent check

Run this block with Node.js (tested with v24.13.0). It enumerates all 1,100 labeled exteriors of orders 0 through 5, every attachment and every ternary cut assignment. It merges identical edge-score vectors before comparing them with each graph. It computes matching-pair counts directly, so the computation assumes the proved exclusion of three-terminal cliques. It uses neither the two-cut certificate nor the proposed extremizer to compute the optima. The final order checks only the subcubic cut formula.

Observed maximum signed excesses in increasing t were all zero through order 3, then [1,0,0,0,0] and [1,1,0,0,0,0]. Both objective variants passed the regular equality and general bounds. The subcubic check passed on 1, 1, 2, 8, 64, 768 and 12,068 graphs respectively at orders 0 through 6.

```js
const check = require("node:assert/strict");
function score(x) {
  return +((x&5)==5) + ((x&10)==10) - ((x&3)==3) - ((x&12)==12);
}
for (let n=0;n<=6;n++) {
  let edges=[];
  for(let i=0;i<n;i++) for(let j=0;j<i;j++) edges.push([i,j]);
  const bits = (f) => edges.reduce((v,[i,j],k)=>v | (f(i,j)<<k),0);
  const pc = x => {let c=0; while(x){c++; x&=x-1;} return c};
  const list=()=>Array.from({length:n+1},()=>new Set());
  const cut=list(), direct=list(), absolute=list();
  for(let d=0;d<3**n;d++) {
    let a=Array.from({length:n},(_,i)=>Math.floor(d/3**i)%3);
    cut[a.filter(x=>x==2).length].add(bits((i,j)=>a[i]==2||a[i]!=a[j]));
  }
  const base=2**edges.length;
  if(n<=5) for(let d=0;d<16**n;d++) {
    let a=Array.from({length:n},(_,i)=>(d>>4*i)&15);
    let t=a.reduce((v,x)=>v+score(x),0);
    let pair=bits((i,j)=>score(a[i]&a[j])>0)+base*bits((i,j)=>score(a[i]&a[j])<0);
    if(t>=0) direct[t].add(pair);
    absolute[Math.abs(t)].add(pair);
  }
  let gaps=Array(n+1).fill(0), sub=0;
  for(let g=0;g<base;g++) {
    let deg=Array(n).fill(0);
    edges.forEach(([i,j],k)=>{if(g>>k&1){deg[i]++;deg[j]++;}});
    let low=deg.every(x=>x<=3), regular=new Set(deg).size<=1;
    if(low) sub++;
    if(n>5&&!low) continue;
    let mc;
    for(let t=0;t<=n;t++) {
      let F=0;
      for(let c of cut[t]) F=Math.max(F,pc(c&g));
      if(!t) mc=F;
      if(low) check.equal(F,Math.min(pc(g),mc+t));
      if(n>5) continue;
      let value=q=>pc(q&g)-pc((q>>>edges.length)&g);
      let M=-Infinity,A=-Infinity;
      for(let q of direct[t]) M=Math.max(M,value(q));
      for(let q of absolute[t]) A=Math.max(A,Math.abs(value(q)));
      check(M>=F && A>=M);
      if(regular) check(M==F && A==F);
      let bound=Math.round((n-t-1)**2/12);
      check(A-F<=bound);
      gaps[t]=Math.max(gaps[t],M-F);
    }
  }
  if(n<=5) gaps.forEach((x,t)=>check.equal(x,Math.round((n-t-1)**2/12)));
  console.log(n,sub,n<=5?gaps:"cuts only");
}
```
