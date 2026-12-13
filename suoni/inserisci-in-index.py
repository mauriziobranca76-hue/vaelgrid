#!/usr/bin/env python3
# Rigenera il blocco suoni dentro index.html (tra i marcatori). Uso: python3 suoni/inserisci-in-index.py
import base64,os,re
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
usati=["metalLatch","metalClick","knifeSlice","doorOpen_1","doorClose_1","creak1","footstep04","footstep05","footstep06","footstep07","footstep08","footstep09","handleCoins","amb_fuoco","amb_pioggia","amb_caverna","amb_vento","amb_notte"]
dati="window.SUONI={"
for n in usati:
    f=[x for x in (os.path.join(base,"suoni",n+e) for e in (".ogg",".mp3",".m4a")) if os.path.exists(x)][0]
    dati+='"%s":"%s",'%(n,base64.b64encode(open(f,"rb").read()).decode())
dati+="};\n"
modulo=open(os.path.join(base,"suoni-modulo.js"),encoding="utf8").read()
blocco="<!--SUONI-INIZIO-->\n<script>\n"+modulo+"</script>\n<!--SUONI-FINE-->\n"
p=os.path.join(base,"index.html");s=open(p,encoding="utf8").read()
if "<!--SUONI-INIZIO-->" in s:
    s=re.sub(r"<!--SUONI-INIZIO-->.*?<!--SUONI-FINE-->\n",lambda m:blocco,s,flags=re.S)
else:
    i=s.rindex("</body>");s=s[:i]+blocco+s[i:]
open(p,"w",encoding="utf8").write(s);print("ok",len(s))
