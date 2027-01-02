// Rank-gated item timers from the recovered JASS. Browser elapsed time starts
// at mode selection; disabled trigger intervals pass without backfilling.
const RANK_SUPPLY=__RANK_SUPPLY__;
let rankSupplyNext={},rankSupplyRevive=0;
function rankSupplyReset(){rankSupplyNext=Object.fromEntries(RANK_SUPPLY.map(d=>[d.trigger,d.interval]));rankSupplyRevive=0;rankSupplyRender()}
function rankSupplyRender(){const e=$('rankSupplyRevive');if(e)e.textContent='REVIVE KITS · '+rankSupplyRevive+' (CO-OP ONLY)'}
function rankSupplyTakeRevive(l){if(!l||l.taken)return false;l.taken=true;rankSupplyRevive++;rankSupplyRender();toast('REVIVE KIT COLLECTED · REQUIRES FALLEN TEAMMATE (CO-OP NOT IMPLEMENTED)');return true}
function rankSupplyUpdate(){
 for(const d of RANK_SUPPLY){
  const due=rankSupplyNext[d.trigger]??d.interval;
  if(elapsed<due)continue;
  // No historical backfill if a rank is not yet reached, and no burst after
  // time is jumped in a controlled scenario. The real loop advances <= .04 s.
  rankSupplyNext[d.trigger]=(Math.floor(elapsed/d.interval)+1)*d.interval;
  if(progressionGold<d.minimumGold)continue;
  for(let i=0;i<d.count;i++)progressionCollectableDrop(d.rawcode,[70,70,W-70,H-70],d.trigger);
  toast('RANK SUPPLY · '+d.count+' '+(SOURCE_ITEM_NAMES[d.rawcode]||d.rawcode).toUpperCase());
 }
}
