function renderFreight(){
 document.getElementById("freightRows").innerHTML=[...freight].sort((a,b)=>a.date.localeCompare(b.date)).map(f=>`<tr><td>${f.date}</td><td class="num">${f.old?money(f.old):"—"}</td><td class="num">${money(f.newRate)}</td><td class="num ${f.old&&f.newRate-f.old>=0?"pos":"neg"}">${f.old?money(f.newRate-f.old):"—"}</td><td class="num">${f.old?pc((f.newRate-f.old)/f.old*100):"—"}</td><td style="text-align:left;color:var(--muted)">${f.note}</td></tr>`).join("");
}

