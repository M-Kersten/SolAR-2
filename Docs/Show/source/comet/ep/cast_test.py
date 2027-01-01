import base64, json, sys
from concurrent.futures import ThreadPoolExecutor
from eleven import call
T={"nl":"[sniffs] Hout... [sniffs] Stof... En... [puzzled] machineolie? [grand, proud] Odette. Ik heb de beste neus van het land. [ecstatic, shouts] Gewéldig!",
   "en":"[sniffs] Wood... [sniffs] Dust... And... [puzzled] machine oil? [grand, proud] Odette. I have the best nose in the country. [ecstatic, shouts] Wonderful!"}
R={"nl":"[cheerful] Hallo, met Rosetta! Ik woon op een komeet. [mischievous] Maar eh... doe eerst een raam open. [laughs] Het went, hoor!",
   "en":"[cheerful] Hello, Rosetta here! I live on a comet. [mischievous] But, er... open a window first. [laughs] You'll get used to it!"}
C=[("nl","Leonie","7kJ33vnB1HkX76L4U5km",T),("nl","LisaTea","SAOUP5N5SWWofScPAMW1",T),("nl","Ruth","yO6w2xlECAQRFP6pX7Hw",T),("nl","Ciska","1kaeyJBMrPKD6MyO9LpA",T),
   ("en","AnnHawes","InPfT8SCsBWmxrEUIkkQ",T),("en","Zara","3JAKMU02E7A7EJ2c1wSw",T),("en","Maria","RU8huomG1ebFQW6nNko3",T),("en","Cruella","WMKg7TxPpPWCryaXE42r",T),
   ("nl","R-Lotte","8B6lPskx1bcErhNkFdqo",R),("nl","R-Julia","T1uvaoKN7LLhSt9tmJUv",R),("en","R-Charlotte","e08a4DxAw2gRDHs73Vg0",R),("en","R-Petra","B1XJcNFgnONPp6VvKGJ6",R)]
def one(c):
    l,n,i,t=c
    try:
        d,cost=call("POST",f"/v1/text-to-speech/{i}/with-timestamps",{"output_format":"mp3_44100_128"},dict(text=t[l],model_id="eleven_v4",seed=7,language_code=l,voice_settings=dict(stability=.35,similarity_boost=.8)))
        open(f"cast/{l}-{n}.mp3","wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"],open(f"cast/{l}-{n}.json","w")); return l,n,"ok",cost,len(t[l])
    except Exception as e: return l,n,str(e)[:300]
import os; os.makedirs("cast",exist_ok=True)
with ThreadPoolExecutor(3) as p:
    for r in p.map(one,C): print(r)
