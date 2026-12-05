// Test driver for the native Scratch menu sprites. It never writes game state
// or submits a fake text answer; every selection goes through the actual hat.
const assert=require('assert/strict');
exports.driveMenus=(rt,v,decide,onError)=>{
    let seen=null;
    const get=n=>v[n].value;
    const find=n=>rt.targets.find(t=>t.getName()===n);
    return setInterval(()=>{
        try{
            if(Number(get('MenüAktiv'))!==1||Number(get('MenüWahl'))!==-1){seen=null;return}
            const kind=String(get('MenüArt')),nr=Number(get('MenüNr'));
            if(seen===nr)return;
            const allowed=String(get('MenüErlaubt')).split('|').filter(Boolean);
            if(!allowed.every(k=>{const t=find('Menü '+k);return t?.visible&&t.getCostumes()[t.currentCostume].name===kind}))return;
            seen=nr;
            const choice=decide(kind,allowed);
            if(choice==null)return; // deliberately hold the screen for a reading-time test
            assert(allowed.includes(String(choice)),kind+': unavailable choice '+choice);
            const t=find('Menü '+choice);
            rt.startHats('event_whenthisspriteclicked',null,t);
        }catch(e){onError(e)}
    },15);
};
