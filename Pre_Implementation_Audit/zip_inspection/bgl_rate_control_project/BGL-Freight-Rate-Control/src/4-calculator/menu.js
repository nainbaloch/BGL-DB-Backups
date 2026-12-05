function syncOldHsd(){
 const od=document.getElementById("cOldDate").value;
 const ov=lookupHsd(od);
 if(ov!==null)document.getElementById("cOld").value=ov.toFixed(2);
 calculate();
}
function calculate(){
 let o=+document.getElementById("cOld").value,n=+document.getElementById("cNew").value,f=+document.getElementById("cFreight").value,i=(+document.getElementById("cImpact").value||50)/100,a=+document.getElementById("cActual").value;
 if(!o||!n||!f){
   document.getElementById("rDiff").textContent="—";document.getElementById("rPct").textContent="—";document.getElementById("rImpact").textContent="—";document.getElementById("rExpected").textContent="—";
   document.getElementById("calcSourceResult").innerHTML=`<div class="source-sheet" style="padding:26px;text-align:center;color:#888;border-style:dashed">Fill Old HSD, Current HSD and Old Freight above, then click Calculate.</div>`;
   document.getElementById("calcResult").innerHTML=`<div class="detail-body" style="color:#888;text-align:center;padding:22px">No calculation yet.</div>`;
   return;
 }
 let oldDate=document.getElementById("cOldDate").value;
 let newDate=document.getElementById("cNewDate").value;
 let effectiveDate=fmtDate(document.getElementById("cEffectiveDate").value);
 let d=n-o,p=o?d/o*100:0,imp=p*i,er=f*imp/100,en=f+er,diff=a-en;
 let freightIncRounded=Math.round(er);
 let newRetail=Math.round(f+freightIncRounded);
 document.getElementById("rDiff").textContent=(d>=0?"+":"")+d.toFixed(2);
 document.getElementById("rPct").textContent=pc(p);
 document.getElementById("rImpact").textContent=pc(imp);
 document.getElementById("rExpected").textContent=money(en);
 document.getElementById("calcSourceResult").innerHTML=`
   <div class="source-sheet">
     <div class="source-title">BGL Freight impact</div>
     <div class="source-effective"><span>New FREIGHT EFFECTIVE FROM</span><span class="date">${effectiveDate}</span></div>
     <div class="source-main-title">Diesel Price impact on Freight</div>
     <div class="source-row header"><div class="desc">Description</div><div class="val">Value</div></div>
     <div class="source-row"><div class="desc">Old Diesel Price&nbsp; <span class="source-link">${fmtDate(oldDate)}&nbsp;&nbsp; PKR/LTR</span></div><div class="val">${o.toFixed(2)}</div></div>
     <div class="source-row"><div class="desc">Diesel Increase (PKR/Ltr)</div><div class="val">${d.toFixed(2)}</div></div>
     <div class="source-row"><div class="desc">New Diesel Price&nbsp; <span class="source-link">${fmtDate(newDate)}&nbsp; PKR /LTR</span></div><div class="val">${n.toFixed(2)}</div></div>
     <div class="source-row"><div class="desc">% Increase in Diesel Price</div><div class="val source-accent">${p.toFixed(2)}%</div></div>
     <div class="source-row"><div class="desc">Impact Transferred <span class="source-link">(50%)</span></div><div class="val source-accent">${Math.round(imp)}%</div></div>
     <div class="source-row"><div class="desc">Old Rates <span style="font-size:12px">(before change in fuel price)</span></div><div class="val">${Math.round(f)}</div></div>
     <div class="source-row"><div class="desc">Freight Increase <span class="source-accent">(${Math.round(imp)}%)</span></div><div class="val">${freightIncRounded}</div></div>
     <div class="source-row source-black"><div class="desc">New Retail Freight</div><div class="val">${Math.round(newRetail)}</div></div>
     <div class="source-row source-black" style="border-bottom:0"><div class="desc">MLCF Announcement rate</div><div class="val">${Math.round(a)}</div></div>
   </div>`;
 document.getElementById("calcResult").innerHTML=`
   <div class="detail-body">
     <div class="detail-row"><span class="label">Old HSD:</span><span class="value">${money(o)}</span></div>
     <div class="detail-row"><span class="label">Current HSD:</span><span class="value">${money(n)}</span></div>
     <div class="detail-row green"><span class="label">HSD Difference:</span><span class="value">${money(d)}</span></div>
     <div class="detail-sep"></div>
     <div class="detail-row orange"><span class="label">HSD Change:</span><span class="value">${pc(p)}</span></div>
     <div class="detail-row orange"><span class="label">50% Impact:</span><span class="value">${pc(imp)}</span></div>
     <div class="detail-sep"></div>
     <div class="detail-row green"><span class="label">Expected Freight INC/DEC:</span><span class="value">${money(er)}</span></div>
     <div class="detail-row green"><span class="label">Expected New Freight:</span><span class="value">${money(en)}</span></div>
     <div class="detail-sep"></div>
     <div class="detail-row"><span class="label">Actual Freight:</span><span class="value">${money(a)}</span></div>
     <div class="detail-sep"></div>
     <div class="detail-row red"><span class="label">Actual vs Expected Difference:</span><span class="value">${money(diff)}</span></div>
   </div>`;
}
function saveCalculatorToData(){
 const effectiveDate=document.getElementById("cEffectiveDate").value;
 const oldDate=document.getElementById("cOldDate").value;
 const newDate=document.getElementById("cNewDate").value;
 const oldH=+document.getElementById("cOld").value;
 const newH=+document.getElementById("cNew").value;
 const oldFreight=+document.getElementById("cFreight").value;
 const actualFreight=+document.getElementById("cActual").value;
 const impact=+document.getElementById("cImpact").value||50;
 if(!effectiveDate||!oldDate||!newDate||!Number.isFinite(oldH)||!Number.isFinite(newH)||!Number.isFinite(oldFreight)||!Number.isFinite(actualFreight)){
   throw new Error("Please fill Old HSD date, Current HSD date, Freight effective date, Old freight and Actual freight before saving.");
 }
 const label=`${fmtDate(oldDate)} → ${fmtDate(newDate)}`;
 const note=`Saved from Calculator · HSD ${label} · ${impact}% impact`;
 const diff=+(newH-oldH).toFixed(2);
 const pctv=oldH?+(diff/oldH*100).toFixed(2):0;

 // 1) Freight History — always a brand-new row, never overwrites an existing one
 freight.push({date:effectiveDate,old:oldFreight,newRate:actualFreight,note,calcBasis:{oldH,newH,pct:pctv,label}});

 // 2) HSD History — always a brand-new row
 hsd.push([oldDate,newDate,oldH,newH,diff,pctv,"From Calculator"]);

 // 3) Basis mapping used by the Date wise Impact table
 persist();
 render();renderFreight();renderHsd();updateKPIHeaders();
}
["cOld","cNew","cFreight","cImpact","cActual","cEffectiveDate","cOldDate","cNewDate"].forEach(id=>document.getElementById(id)?.addEventListener("input",calculate));
