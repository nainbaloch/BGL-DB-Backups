#!/usr/bin/env python3
"""Assemble dist/ from src/.  Usage: python build.py   (never edit dist/ by hand)
dist/<N-menu>/  = ONE menu: index.html (self-contained, single nav item) + blogger-gadget.html + SKILL.md + PROJECT_MANIFEST.md + BUSINESS_RULES.md
dist/all-in-one/ = the 4 menus together as tabs (index.html + blogger-gadget.html)"""
import os,re,json,shutil
R=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(R,'src'); D=os.path.join(R,'dist')
rd=lambda p:open(os.path.join(S,p),encoding='utf-8').read()
MENUS=json.load(open(os.path.join(S,'menus.json'),encoding='utf-8'))
shell,css,core,stubs,logo=rd('shared/shell.html'),rd('shared/styles.css'),rd('shared/core.js'),rd('shared/stubs.js'),rd('shared/logo.b64').strip()
shutil.rmtree(D,ignore_errors=True)
def W(path,t):
    os.makedirs(os.path.dirname(os.path.join(D,path)),exist_ok=True); open(os.path.join(D,path),'w',encoding='utf-8').write(t)
def nav(m=None):
    if m: return '<nav><a class="navlink active" href="index.html">%s</a></nav>'%m['title']   # ONE menu per page
    return '<nav>'+''.join('<button class="%s" onclick="tab(\'%s\',this)">%s</button>'%('active' if i==0 else '',x['id'],x['title']) for i,x in enumerate(MENUS))+'</nav>'
def page(content,navhtml,title,js):
    return (shell.replace('{{NAV}}',navhtml).replace('{{CONTENT}}',content).replace('{{STYLE}}','<style>'+css+'</style>')
            .replace('{{SCRIPT}}','<script>\n'+js+'\n</script>').replace('{{TITLE}}',title).replace('{{LOGO}}','data:image/png;base64,'+logo))
def gadget(html):
    font=re.search(r'<link href="(https://fonts\.googleapis\.com[^"]+)" rel="stylesheet">',html).group(1)
    xl=re.search(r'<script src="(https://cdn\.jsdelivr\.net[^"]+)"></script>',html).group(1)
    body=re.search(r'<body>(.*?)</body>',html,re.S).group(1)
    return "<style>\n@import url('%s');\n%s\n</style>\n<script src=\"%s\"></script>\n%s\n"%(font,css,xl,body)
for m in MENUS:
    sec=rd(m['folder']+'/menu.html').replace('class="panel"','class="panel active"',1)
    html=page(sec,nav(m),m['title']+' · BGL Freight Rate Control',stubs+'\n'+core+'\n'+rd(m['folder']+'/menu.js')+'\nboot();')
    W(m['folder']+'/index.html',html); W(m['folder']+'/blogger-gadget.html',gadget(html))
    for f in ('SKILL.md','PROJECT_MANIFEST.md','BUSINESS_RULES.md'):
        shutil.copy(os.path.join(S,m['folder'],f),os.path.join(D,m['folder'],f))
secs='\n'.join(rd(m['folder']+'/menu.html') for m in MENUS)
allhtml=page(secs,nav(),'Bridgeline Global Logistics — Freight Rate Control',core+'\n'+'\n'.join(rd(m['folder']+'/menu.js') for m in MENUS)+'\nboot();')
W('all-in-one/index.html',allhtml); W('all-in-one/blogger-gadget.html',gadget(allhtml))
print('built:',sorted(os.listdir(D)))
