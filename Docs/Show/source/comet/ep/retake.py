import record, sys, os
from concurrent.futures import ThreadPoolExecutor
O,W,Ro="SAOUP5N5SWWofScPAMW1","Jn7U4vF8ZkmjZIZRn4Uk","8B6lPskx1bcErhNkFdqo"
L=[("nl","e10",Ro,["[laughs] Je went eraan! [cheerful] Doei!","[laughs] Het went vanzelf! Doei!"]),
   ("nl","f5",O,["[sniffs] [disgusted] En... azijn!","[sniffs] [disgusted, shouts] Azijn!"]),
   ("nl","g11-Odette",O,["[delighted, shouts] Maar geur!","[amazed, happy] Het is een geur!"]),
   ("nl","g11-Wubbo",W,["[delighted, shouts] Maar geur!","[joyful] Het is een geur!"]),
   ("nl","g10",O,["[whispering, amazed] Geen vuur..."]),
   ("en","f5","InPfT8SCsBWmxrEUIkkQ",["[sniffs] [disgusted] And... vinegar!"])]
record.LANG="nl"; J=[]
for l,i,v,ts in L:
    for a,t in enumerate(ts):
        for s in (11,12): J.append((l,(f"{i}_r{a}{s}",v,"eleven_v4",.4,t,"",s)))
for n,(v,tag) in enumerate(record.CROWD[:4]): J.append(("nl",(f"b5-{n}_r",v,"eleven_v4",.5,"[excited, loud] Eerst... de koffer!","",21)))
tot=0
for l in ("nl","en"):
    record.LANG=l
    with ThreadPoolExecutor(3) as p: tot+=sum(p.map(record.one,[j for k,j in J if k==l]))
print("credits",tot)
