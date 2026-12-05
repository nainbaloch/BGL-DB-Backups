function updateKPIHeaders(){
 let lastF=[...freight].sort((a,b)=>a.date.localeCompare(b.date)).slice(-1)[0];
 document.getElementById("latest").textContent=lastF?money(lastF.newRate):"—";
 let lastH=[...hsd].sort((a,b)=>a[1].localeCompare(b[1])).slice(-1)[0];
 document.getElementById("latestHsd").textContent=lastH?money(lastH[3]):"—";
}
function renderRecommendationTrail(trail){
 const sub=document.getElementById("trailSubtitle");
 const el=document.getElementById("trailRows");
 if(!el)return;
 if(!trail.fb){
   if(sub)sub.textContent="Add at least one freight entry from the Calculator to start tracking recommendations.";
   el.innerHTML=`<tr><td colspan="4" style="text-align:center;color:var(--muted);padding:16px">No freight baseline yet.</td></tr>`;
   return;
 }
 if(sub)sub.textContent=`Baseline: ${money(trail.fb.baseline.newRate)} effective ${trail.fb.baseline.date}, set against HSD ${trail.fb.oldHsdRef.toFixed(2)}. Every HSD rate logged after this date is projected forward using the same ${(( +document.getElementById("impact")?.value||50)).toFixed(0)}% impact.`;
 if(!trail.rows.length){
   el.innerHTML=`<tr><td colspan="4" style="text-align:center;color:var(--muted);padding:16px">No HSD readings logged yet after ${trail.fb.baseline.date}. Add today's rate in the HSD History tab.</td></tr>`;
   return;
 }
 el.innerHTML=trail.rows.map(r=>`<tr><td>${r.date}</td><td class="num">${r.currentHsd.toFixed(2)}</td><td class="num ${r.changePct>=0?"pos":"neg"}">${pc(r.changePct)}</td><td class="num">${money(r.recommended)}</td></tr>`).join("");
}
function computeAuditRows(){
 let from=document.getElementById("from").value,to=document.getElementById("to").value,month=document.getElementById("month").value,st=document.getElementById("status").value,fu=document.getElementById("fuel").value,impact=(+document.getElementById("impact").value||50)/100;
 let rows=freight.map((f,i)=>({f,i})).filter(({f})=>f.date>=from&&f.date<=to).map(({f,i})=>{
  let b=getBasisFor(f);
  if(!b)return {...f,status:"Basis Pending",idx:i};
  let hp=b[2],ep=hp*impact,er=f.old*ep/100,actual=f.newRate-f.old,ap=f.old?actual/f.old*100:0;
  return {...f,oldH:b[0],newH:b[1],hDiff:b[1]-b[0],hp,ep,er,expected:f.old+er,actual,ap,variance:ap-ep,status:status(ap,ep),basis:b,idx:i};
 });
 if(month!="all")rows=rows.filter(r=>r.date.slice(5,7)==month);
 if(st!="All")rows=rows.filter(r=>r.status==st);
 if(fu!="All")rows=rows.filter(r=>r.hp!==undefined&&(fu=="Positive"?r.hp>=0:r.hp<0));
 rows.sort((a,b)=>a.date.localeCompare(b.date));
 return rows;
}
function render(){
 let rows=computeAuditRows();
 document.getElementById("auditRows").innerHTML=rows.map(r=>{
  const actions=`<td class="row-actions"><button class="mini" onclick="editAuditRow(${r.idx})">Edit</button><button class="mini danger" onclick="deleteAuditRow(${r.idx})">Delete</button></td>`;
  if(r.status=="Basis Pending")return `<tr><td>${r.date}</td><td>Pending</td><td colspan="11" style="text-align:left">Actual freight ${money(r.newRate)} · ${r.note}</td><td>—</td><td><span class="badge under">Basis Pending</span></td><td class="remark">Enter the actual HSD revision basis before judging formula compliance.</td>${actions}</tr>`;
  return `<tr><td>${r.date}</td><td>${r.basis[3]}</td><td class="num">${r.oldH.toFixed(2)}</td><td class="num">${r.newH.toFixed(2)}</td><td class="num ${r.hDiff>=0?"pos":"neg"}">${r.hDiff>=0?"+":""}${r.hDiff.toFixed(2)}</td><td class="num ${r.hp>=0?"pos":"neg"}">${pc(r.hp)}</td><td class="num">${money(r.old)}</td><td class="num">${pc(r.ep)}</td><td class="num">${money(r.er)}</td><td class="num">${money(r.expected)}</td><td class="num">${money(r.newRate)}</td><td class="num">${money(r.actual)}</td><td class="num">${pc(r.ap)}</td><td class="num ${r.variance>=0?"pos":"neg"}">${pc(r.variance)}</td><td><span class="badge ${r.status=="Aligned"?"aligned":r.status=="Over Adjusted"?"over":r.status=="Under Adjusted"?"under":"mismatch"}">${r.status}</span></td><td class="remark">${r.note}</td>${actions}</tr>`;
 }).join("");
 const trail=computeRecommendationTrail();
 let recFreightVal=null,recDiffVal=null;
 if(trail.rows.length){
   const last=trail.rows[trail.rows.length-1];
   recFreightVal=last.recommended;
   recDiffVal=last.recommended-trail.fb.baseline.newRate;
 }else if(trail.fb){
   recFreightVal=trail.fb.baseline.newRate;
   recDiffVal=0;
 }
 if(recFreightVal!=null){
   document.getElementById("recFreight").textContent=money(recFreightVal);
   document.getElementById("recDiff").textContent=(recDiffVal>=0?"+":"−")+"Rs "+Math.abs(recDiffVal).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2});
 }else{
   document.getElementById("recFreight").textContent="—";
   document.getElementById("recDiff").textContent="—";
 }
 renderRecommendationTrail(trail);
}
function editAuditRow(idx){
 const f=freight[idx];if(!f)return;
 const b=getBasisFor(f),p=b?String(b[3]||"").split("→").map(s=>s.trim()):[];
 applyDraft({cEffectiveDate:f.date,cFreight:f.old==null?"":f.old,cActual:f.newRate==null?"":f.newRate,cOldDate:b?shortToIso(p[0]||""):"",cNewDate:b?shortToIso(p[1]||""):"",cOld:b?b[0]:"",cNew:b?b[1]:""});
 setSaveStatus("Loaded "+f.date+" for reference — change values & click Save to add a fresh entry");
}
function deleteAuditRow(idx){
 const f=freight[idx];
 if(!f)return;
 if(!confirm("Delete this freight entry ("+f.date+")? Its HSD basis travels with it and will be removed too."))return;
 freight.splice(idx,1);
 persist();
 render();renderFreight();updateKPIHeaders();
 setSaveStatus("Deleted "+f.date);
}
function resetAll(){
 document.getElementById("from").value="2026-06-27";
 document.getElementById("to").value="2026-09-09";
 document.getElementById("month").value="all";
 document.getElementById("status").value="All";
 document.getElementById("fuel").value="All";
 document.getElementById("impact").value=50;
 render();
}
["from","to","month","status","fuel","impact"].forEach(id=>document.getElementById(id)?.addEventListener("input",render));
