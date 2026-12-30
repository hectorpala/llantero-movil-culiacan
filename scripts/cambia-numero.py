"""Cambia por separado el número de LLAMADAS y el de WHATSAPP en todo el sitio (páginas, main.js y generadores).
Uso: python3 scripts/cambia-numero.py --llamadas 6673922273 --whatsapp 6674787021 [--ver]
Es WhatsApp: wa.me/…, texto dentro de un enlace wa.me, o texto «WhatsApp: / WhatsApp al». Todo lo demás es llamada."""
import re,subprocess,sys,argparse,collections
p=argparse.ArgumentParser(); p.add_argument('--llamadas',required=True); p.add_argument('--whatsapp',required=True); p.add_argument('--ver',action='store_true'); a=p.parse_args()
for n in(a.llamadas,a.whatsapp): assert re.fullmatch(r'\d{10}',n),'10 dígitos'
CONOCIDOS=['6673922273','6674787021',a.llamadas,a.whatsapp]
N=re.compile('|'.join(sorted({f'{n[:3]}([ .-]*){n[3:6]}([ .-]*){n[6:]}' for n in CONOCIDOS})))
def es_wa(t,i):
    antes=t[max(0,i-60):i]
    if re.search(r'(wa\.me/\+?(52)?|phone=(52)?|\b(WA|WHATSAPP)\s*=\s*"(52)?)$',antes): return True
    if re.search(r'(tel:|telephone"\s*:\s*")[+\d ]*$',antes): return False
    if re.search(r'whatsapp(:| al)\s*(\+?52 ?)?$',antes,re.I): return True
    j=t.rfind('<a ',max(0,i-1500),i)
    return j>=0 and '</a>' not in t[j:i] and 'wa.me/' in t[j:t.find('>',j)]
fs=[f for f in subprocess.check_output(['git','ls-files','*.html','*.js','*.py'],text=True).split('\n') if f and not f.startswith('node_modules') and not f.endswith('cambia-numero.py')]
c=collections.Counter(); raros=collections.Counter()
for f in fs:
    t=open(f,encoding='utf-8',newline='').read()
    def r(m):
        w=es_wa(t,m.start()); n=a.whatsapp if w else a.llamadas; c['whatsapp' if w else 'llamadas']+=1
        if not re.search(r'(tel:\+52|wa\.me/52|telephone": ?"\+?5?2? ?)$',t[max(0,m.start()-20):m.start()]): raros[('WA ' if w else 'TEL ')+re.sub(r'\s+',' ',t[max(0,m.start()-45):m.start()])[-38:]]+=1
        g=[x for x in m.groups() if x is not None]; return n[:3]+g[0]+n[3:6]+g[1]+n[6:]
    s=N.sub(r,t)
    if s!=t and not a.ver: open(f,'w',encoding='utf-8',newline='').write(s)
print(dict(c)); [print(v,k) for k,v in raros.most_common()] if a.ver else None
