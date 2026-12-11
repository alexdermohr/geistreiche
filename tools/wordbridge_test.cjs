// Independent oracle for visible word-bridge states; no bot-table dependence.
const edges=[];
const adjacent=(i,j)=>Math.abs(Math.floor((i-1)/5)-Math.floor((j-1)/5))+Math.abs((i-1)%5-(j-1)%5)===1;
for(let i=1;i<=15;i++)for(let j of [i+1,i+5])if(j<=15&&adjacent(i,j))edges.push([i,j]);
const has=(mask,i)=>!!(mask&(1<<(i-1)));
const runes=[3,8,13];
const maskOf=m=>edges[m-1].reduce((n,i)=>n|(1<<(i-1)),0);
const runesInEdge=m=>edges[m-1].filter(i=>runes.includes(i)).length;
const state=get=>{const layout=Number(get('WortLayout'));return {layout,wa:Number(get('WortAngriff')),wd:Number(get('WortAbwehr')),valid:get('WortGueltig').slice((layout-1)*22,layout*22).map(Number)}};
const legal=z=>edges.map(([i,j],k)=>k+1).filter(m=>{
  if(!z.valid[m-1]||(maskOf(m)&(z.wa|z.wd)))return false;
  const attack=z.side===z.a, own=attack?z.wa:z.wd, home=attack?0:4;
  return edges[m-1].some(i=>(i-1)%5===home||Array.from({length:15},(_,j)=>j+1).some(j=>has(own,j)&&adjacent(i,j)));
});
const score=z=>{const a=runes.filter(i=>has(z.wa,i)).length,d=runes.filter(i=>has(z.wd,i)).length;return z.a===1?[a,d]:[d,a]};
const transition=(z,m)=>{
  const attack=z.side===z.a,wa=attack?z.wa|maskOf(m):z.wa,wd=attack?z.wd:z.wd|maskOf(m);
  const p={...z,wa,wd},points=score(p);
  let next=3-z.side,ended=points.some(x=>x>=2);
  if(!ended&&!legal({...p,side:next}).length){next=z.side;ended=!legal({...p,side:next}).length}
  return {wa,wd,points,next,ended,r:z.r,reset:false};
};
const key=z=>(((z.layout-1)*32768+z.wa)*32768+z.wd)*2+Number(z.side!==z.a);
const memo=new Map();
const value=z=>{
  const k=key(z);if(memo.has(k))return memo.get(k);
  const points=score(z),ms=legal(z);let v;
  if(points.some(x=>x>=2)||(!ms.length&&!legal({...z,side:3-z.side}).length))v=Number(points[z.a-1]>points[2-z.a]);
  else if(!ms.length)v=value({...z,side:3-z.side});
  else v=(z.side===z.a?Math.max:Math.min)(...ms.map(m=>actionValue(z,m)));
  memo.set(k,v);return v;
};
const actionValue=(z,m)=>{const p=transition(z,m);return p.ended?Number(p.points[z.a-1]>p.points[2-z.a]):value({...z,...p,side:p.next})};
module.exports={edges,state,legal,transition,key,runesInEdge,actionValue};
