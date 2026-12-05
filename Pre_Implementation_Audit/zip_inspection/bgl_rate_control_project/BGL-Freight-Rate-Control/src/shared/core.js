const freight=[
{date:"2026-06-12",old:null,newRate:3421,note:"Management supplied rate; previous basis not included."},
{date:"2026-07-19",old:3421,newRate:3568,note:"Management supplied rate history."},
{date:"2026-07-25",old:3568,newRate:3673,note:"Management supplied rate history."},
{date:"2026-08-03",old:3673,newRate:3734,note:"Management supplied rate history; official example basis is HSD 24-Jul → 01-Aug."},
{date:"2026-08-17",old:3734,newRate:3674,note:"Management supplied rate history."},
{date:"2026-08-23",old:3674,newRate:3564,note:"Management supplied rate history; source wording was '23-Aug-26 to Today'."},
{date:"2026-09-09",old:3564,newRate:3623,note:"Latest management supplied rate; exact HSD revision basis pending."}
];

const hsd=[
["2026-06-27","2026-07-03",311.47,311.47,0,0,""],
["2026-07-04","2026-07-10",311.47,309.50,-1.97,-0.6,""],
["2026-07-11","2026-07-17",309.50,323.30,13.80,4.5,""],
["2026-07-18","2026-07-21",323.30,354.35,31.05,9.6,""],
["2026-07-22","2026-07-22",354.35,367.21,12.86,3.6,""],
["2026-07-23","2026-07-23",367.21,375.04,7.83,2.1,"Duplicate source entry"],
["2026-07-24","2026-07-24",375.04,378.66,3.62,1.0,""],
["2026-07-25","2026-07-27",378.66,383.46,4.80,1.3,""],
["2026-07-28","2026-07-28",383.46,386.83,3.37,0.9,""],
["2026-07-29","2026-07-29",386.83,388.38,1.55,0.4,""],
["2026-07-30","2026-07-30",388.38,390.62,2.24,0.6,""],
["2026-07-31","2026-07-31",390.62,393.04,2.42,0.6,""],
["2026-08-01","2026-08-03",393.04,392.38,-0.66,-0.2,""],
["2026-08-04","2026-08-04",392.38,389.93,-2.45,-0.6,""],
["2026-08-05","2026-08-05",389.93,385.86,-4.07,-1.0,""],
["2026-08-06","2026-08-06",385.86,383.86,-2.00,-0.5,""],
["2026-08-07","2026-08-07",383.86,382.36,-1.50,-0.4,""],
["2026-08-08","2026-08-11",382.36,380.86,-1.50,-0.4,""],
["2026-08-12","2026-08-12",380.86,382.25,1.39,0.4,""],
["2026-08-13","2026-08-01",382.25,382.79,0.54,0.1,"Invalid End Date in source"],
["2026-08-14","2026-08-17",382.79,383.95,1.16,0.3,""],
["2026-08-18","2026-08-18",383.95,390.42,6.47,1.7,""],
["2026-08-19","2026-08-19",390.42,395.69,5.27,1.3,""],
["2026-08-20","2026-08-20",395.69,363.09,-32.60,-8.2,""],
["2026-08-21","2026-08-21",363.09,364.70,1.61,0.4,""],
["2026-08-22","2026-08-24",364.70,368.29,3.59,1.0,""],
["2026-08-25","2026-08-25",368.29,370.69,2.40,0.7,""],
["2026-08-26","2026-08-27",370.69,371.08,0.39,0.1,""],
["2026-08-28","2026-08-28",371.08,371.61,0.53,0.1,""],
["2026-08-29","2026-08-31",371.61,371.44,-0.17,0.0,""],
["2026-09-01","2026-09-01",371.44,370.41,-1.03,-0.3,""],
["2026-09-02","2026-09-02",370.41,370.92,0.51,0.1,""],
["2026-09-03","2026-09-03",370.92,372.03,1.11,0.3,""],
["2026-09-04","2026-09-04",372.03,374.41,2.38,0.6,""],
["2026-09-05","2026-09-07",374.41,378.05,3.64,1.0,""],
["2026-09-08","2026-09-08",378.05,381.77,3.72,1.0,""]
];

const basis={
"2026-07-19":[323.30,354.35,9.6,"18-Jul → 21-Jul"],
"2026-07-25":[354.35,378.66,6.86,"22-Jul → 24-Jul"],
"2026-08-03":[378.66,392.38,3.62,"24-Jul → 01-Aug"],
"2026-08-17":[392.38,383.95,-2.15,"01-Aug → 17-Aug"],
"2026-08-23":[383.95,368.29,-4.08,"17-Aug → 24-Aug"]
};

function money(x){return "Rs "+Number(x).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2})}
function pc(x){return (x>=0?"+":"")+Number(x).toFixed(2)+"%"}
function status(actual,expected){
 if(Math.abs(actual-expected)<=.50)return "Aligned";
 if(Math.sign(actual)!==Math.sign(expected)&&Math.abs(actual)>.01&&Math.abs(expected)>.01)return "Direction Mismatch";
 return Math.abs(actual)>Math.abs(expected)?"Over Adjusted":"Under Adjusted";
}
function getBasisFor(f){
 return f.calcBasis ? [f.calcBasis.oldH,f.calcBasis.newH,f.calcBasis.pct,f.calcBasis.label] : basis[f.date];
}
function hsdAsOf(dateIso){
 let candidates=hsd.filter(x=>x[1]&&x[1]<=dateIso).sort((a,b)=>b[1].localeCompare(a[1]));
 return candidates.length?candidates[0][3]:null;
}
function getFreightBaseline(){
 let sorted=[...freight].sort((a,b)=>b.date.localeCompare(a.date));
 let baseline=sorted[0];
 if(!baseline)return null;
 let b=getBasisFor(baseline);
 let oldHsdRef=b?b[1]:hsdAsOf(baseline.date);
 if(oldHsdRef==null)return null;
 return {baseline,oldHsdRef};
}
function computeRecommendationTrail(){
 const fb=getFreightBaseline();
 if(!fb)return {fb:null,rows:[]};
 const impactPct=(+document.getElementById("impact")?.value||50)/100;
 const rows=[...hsd].filter(x=>x[1]&&x[1]>fb.baseline.date).sort((a,b)=>a[1].localeCompare(b[1])).map(x=>{
  const currentHsd=x[3];
  const changePct=fb.oldHsdRef?((currentHsd-fb.oldHsdRef)/fb.oldHsdRef*100):0;
  const appliedPct=changePct*impactPct;
  const recommended=fb.baseline.newRate+(fb.baseline.newRate*appliedPct/100);
  return {date:x[1],currentHsd,changePct,recommended};
 });
 return {fb,rows};
}
function fmtDate(iso){
 if(!iso)return "—";
 const d=new Date(iso+"T00:00:00");
 const months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
 return String(d.getDate()).padStart(2,"0")+"-"+months[d.getMonth()]+"-"+String(d.getFullYear()).slice(-2);
}
function lookupHsd(date){
 if(!date)return null;
 for(const x of hsd){
   if(x[0]===date)return x[2];
   if(x[1]===date)return x[3];
 }
 return null;
}
function shortToIso(s){
 const m=String(s||"").match(/(\d{1,2})-([A-Za-z]{3})(?:-(\d{2,4}))?/);
 if(!m)return "";
 const months={Jan:"01",Feb:"02",Mar:"03",Apr:"04",May:"05",Jun:"06",Jul:"07",Aug:"08",Sep:"09",Oct:"10",Nov:"11",Dec:"12"};
 let yr=m[3]?(m[3].length===2?"20"+m[3]:m[3]):"2026";
 return yr+"-"+(months[m[2]]||"01")+"-"+m[1].padStart(2,"0");
}
function setSaveStatus(msg){const s=document.getElementById("saveStatus");if(s){s.textContent=msg;setTimeout(()=>{s.textContent=""},3200)}}
function downloadBlob(content,filename,type){
 const blob=new Blob([content],{type});
 const a=document.createElement("a");
 a.href=URL.createObjectURL(blob);a.download=filename;
 document.body.appendChild(a);a.click();a.remove();
 URL.revokeObjectURL(a.href);
}
function saveDashboard(){
 const active=document.querySelector(".panel.active")?.id;
 try{
   if(active==="calc"){
     saveCalculatorToData();
     setSaveStatus("Saved ✓ — added to Date wise Impact, Freight & HSD");
   }else{
     downloadBlob(JSON.stringify({freight,hsd,basis},null,2),"bgl-freight-data.json","application/json");
     setSaveStatus("Backup downloaded ✓");
   }
 }catch(e){
   console.error(e);
   setSaveStatus("Save failed");
   alert("Could not save: "+(e.message||"please try again."));
 }
}
function loadFromFile(e){
 const file=e.target.files[0];if(!file)return;
 const reader=new FileReader();
 reader.onload=()=>{
   try{
     const data=JSON.parse(reader.result);
     if(Array.isArray(data.freight)){freight.length=0;freight.push(...data.freight);}
     if(Array.isArray(data.hsd)){hsd.length=0;hsd.push(...data.hsd);}
     if(data.basis&&typeof data.basis==="object"){Object.keys(basis).forEach(k=>delete basis[k]);Object.assign(basis,data.basis);}
     persist();render();renderFreight();renderHsd();calculate();updateKPIHeaders();
     setSaveStatus("Loaded ✓");
   }catch(err){alert("Could not read this file — it is not a valid backup created by this tool.");}
 };
 reader.readAsText(file);
 e.target.value="";
}
function exportCSV(){
 calculate();
 const rows=[];
 rows.push(["Date wise Freight Impact"]);
 rows.push(["Freight Date","HSD Basis","Old HSD","Current HSD","HSD Diff","HSD %","Old Freight","Expected %","Expected Inc/Dec","Expected New Freight","Actual Freight","Actual %","Variance pp","Status","Recommendation"]);
 const impact=(+document.getElementById("impact").value||50)/100;
 [...freight].sort((a,b)=>a.date.localeCompare(b.date)).forEach(f=>{
   const b=getBasisFor(f);
   if(!b) rows.push([f.date,"Pending","","","","",f.old??"", "","", "",f.newRate,"","","Basis Pending",f.note]);
   else {const hp=b[2],ep=hp*impact,er=f.old*ep/100,act=f.newRate-f.old,ap=f.old?act/f.old*100:0;rows.push([f.date,b[3],b[0],b[1],b[1]-b[0],hp,f.old,ep,er,f.old+er,f.newRate,ap,ap-ep,status(ap,ep),f.note])}
 });
 const csv=rows.map(r=>r.map(v=>{const x=String(v??"");return /[",\n]/.test(x)?'"'+x.replace(/"/g,'""')+'"':x}).join(",")).join("\n");
 downloadBlob("\ufeff"+csv,"Bridgeline_Freight_Rate_Control.csv","text/csv;charset=utf-8;");
}
function exportExcel(){
 calculate();
 if(typeof XLSX==="undefined"){alert("Excel export library did not load — check your internet connection and try again, or use Export CSV instead.");return;}
 const impact=(+document.getElementById("impact").value||50)/100;
 const auditRows=[["Freight Date","HSD Basis","Old HSD","Current HSD","HSD Diff","HSD %","Old Freight","Expected %","Expected Inc/Dec","Expected New Freight","Actual Freight","Actual %","Variance pp","Status","Recommendation"]];
 [...freight].sort((a,b)=>a.date.localeCompare(b.date)).forEach(f=>{
   const b=getBasisFor(f);
   if(!b) auditRows.push([f.date,"Pending","","","","",f.old??"","","","",f.newRate,"","","Basis Pending",f.note]);
   else{const hp=b[2],ep=hp*impact,er=f.old*ep/100,act=f.newRate-f.old,ap=f.old?act/f.old*100:0;auditRows.push([f.date,b[3],b[0],b[1],b[1]-b[0],hp,f.old,ep,er,f.old+er,f.newRate,ap,ap-ep,status(ap,ep),f.note]);}
 });
 const freightRows=[["Effective Date","Old Freight","New Freight","Change Rs","Change %","Source / Note"]];
 [...freight].sort((a,b)=>a.date.localeCompare(b.date)).forEach(f=>{const c=f.old?f.newRate-f.old:"";freightRows.push([f.date,f.old??"",f.newRate,c,f.old?(c/f.old*100).toFixed(2)+"%":"",f.note]);});
 const hsdRows=[["Start","End","Old HSD","Current HSD","Difference","Change %","Data Flag"]];
 [...hsd].sort((a,b)=>a[0].localeCompare(b[0])).forEach(x=>hsdRows.push([x[0],x[1],x[2],x[3],x[4],x[5],x[6]||"OK"]));
 const wb=XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(wb,XLSX.utils.aoa_to_sheet(auditRows),"Date wise Impact");
 XLSX.utils.book_append_sheet(wb,XLSX.utils.aoa_to_sheet(freightRows),"Freight History");
 XLSX.utils.book_append_sheet(wb,XLSX.utils.aoa_to_sheet(hsdRows),"HSD History");
 XLSX.writeFile(wb,"Bridgeline_Freight_Rate_Control.xlsx");
 setSaveStatus("Excel downloaded ✓");
}
function printPDF(){ window.print(); }
function tab(id,b){
 if(!document.getElementById(id)){location.href=PAGES[id];return;}
 document.querySelectorAll(".panel").forEach(x=>x.classList.remove("active"));
 document.getElementById(id).classList.add("active");
 document.querySelectorAll("nav button").forEach(x=>x.classList.remove("active"));
 if(b){b.classList.add("active");}
 else{
   const labels={dateimpact:"Date wise Impact",freight:"Freight History",hsd:"HSD History",calc:"Calculator"};
   document.querySelectorAll("nav button").forEach(btn=>{if(btn.textContent.trim()===labels[id])btn.classList.add("active")});
 }
}

const PAGES={dateimpact:"../1-date-wise-impact/index.html",freight:"../2-freight-history/index.html",hsd:"../3-hsd-history/index.html",calc:"../4-calculator/index.html"};
const STORE_KEY="bgl_frc_state_v1",DRAFT_KEY="bgl_frc_draft";
function persist(){try{localStorage.setItem(STORE_KEY,JSON.stringify({freight,hsd,basis}))}catch(e){}}
function restore(){try{const s=JSON.parse(localStorage.getItem(STORE_KEY)||"null");if(!s)return;
 if(Array.isArray(s.freight)){freight.length=0;freight.push(...s.freight)}
 if(Array.isArray(s.hsd)){hsd.length=0;hsd.push(...s.hsd)}
 if(s.basis&&typeof s.basis==="object"){Object.keys(basis).forEach(k=>delete basis[k]);Object.assign(basis,s.basis)}}catch(e){}}
function applyDraft(d){
 if(document.getElementById("cOld")){Object.keys(d).forEach(k=>{const e=document.getElementById(k);if(e)e.value=d[k]});tab("calc");calculate();}
 else{try{localStorage.setItem(DRAFT_KEY,JSON.stringify(d))}catch(e){}location.href=PAGES.calc;}
}
function consumeDraft(){try{const r=localStorage.getItem(DRAFT_KEY);if(!r||!document.getElementById("cOld"))return;localStorage.removeItem(DRAFT_KEY);
 const d=JSON.parse(r);Object.keys(d).forEach(k=>{const e=document.getElementById(k);if(e)e.value=d[k]});calculate();setSaveStatus("Loaded for reference — change values & Save to add a fresh entry")}catch(e){}}
function boot(){restore();render();renderFreight();renderHsd();calculate();updateKPIHeaders();consumeDraft();}
