function addDailyHsd(){
 const start=document.getElementById("dhStart").value;
 const end=document.getElementById("dhEnd").value;
 const o=+document.getElementById("dhOld").value;
 const n=+document.getElementById("dhNew").value;
 if(!start||!end||!Number.isFinite(o)||!Number.isFinite(n)){
   alert("Please fill Start date, End date, Old HSD and Current HSD.");
   return;
 }
 const diff=+(n-o).toFixed(2);
 const pctv=o?+(diff/o*100).toFixed(2):0;
 hsd.push([start,end,o,n,diff,pctv,""]);
 document.getElementById("dhOld").value="";
 document.getElementById("dhNew").value="";
 persist();
 renderHsd();
 render();
 updateKPIHeaders();
 setSaveStatus("HSD rate added ✓ — recommendation updated");
}
function renderHsd(){
 document.getElementById("hsdRows").innerHTML=[...hsd].sort((a,b)=>a[0].localeCompare(b[0])).map(x=>`<tr><td>${x[0]}</td><td>${x[1]}</td><td class="num">${x[2].toFixed(2)}</td><td class="num">${x[3].toFixed(2)}</td><td class="num ${x[4]>=0?"pos":"neg"}">${x[4]>=0?"+":""}${x[4].toFixed(2)}</td><td class="num ${x[4]>=0?"pos":"neg"}">${pc(x[5])}</td><td style="text-align:left;color:var(--muted)">${x[6]||"OK"}</td></tr>`).join("");
}

