"""record.py nl|en [id ...]   records every line that isn't there yet, two takes each."""
import base64, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from eleven import call
from script import LINES
JOHN=("Jn7U4vF8ZkmjZIZRn4Uk",)
VOICE=dict(
 nl=dict(Odette=("SAOUP5N5SWWofScPAMW1","eleven_v4",.35), Wubbo=("Jn7U4vF8ZkmjZIZRn4Uk","eleven_v4",.42), Rosetta=("8B6lPskx1bcErhNkFdqo","eleven_v4",.4), Visitor=("tvFp0BgJPrEXGoDhDIA4","eleven_v4",.4)),
 en=dict(Odette=("InPfT8SCsBWmxrEUIkkQ","eleven_v4",.35), Wubbo=("Jn7U4vF8ZkmjZIZRn4Uk","eleven_multilingual_v2",.35), Rosetta=("e08a4DxAw2gRDHs73Vg0","eleven_v4",.4), Visitor=("tvFp0BgJPrEXGoDhDIA4","eleven_v4",.4)))
CROWD=[("nDJIICjR9zfJExIFeSCN","[shouting, excited child]"),("1jR8l3dNgd4OQs6kxgaF","[shouting, excited]"),("7qdUFMklKPaaAVMsBTBt","[shouting, cheerful]"),("h5EerLZbdVHFXe9rEGjM","[shouting, joyful child]"),("Jn7U4vF8ZkmjZIZRn4Uk","[shouting, cheerful]")]
# Wubbo's mood: a tag for the Dutch model, a sentence that isn't spoken for the English one
MOOD=dict(a3=("[cheerful, surprised]","He jumped up from behind the counter and called out happily:"),a5=("[curious]","He leaned forward, very curious, and asked:"),a8=("[excited]","His eyes lit up, and he called out proudly:"),
 b1=("[proud, like a salesman]","He held up the brochure like a proud salesman and announced:"),b4=("[nervous, quickly]","He looked away nervously and said quickly:"),b7=("[puzzled]","He looked at it, very puzzled, and asked:"),c1=("[curious, playful]","He turned to the children and asked in a playful, mysterious voice:"),
 d3=("[baffled]","He could not believe it and asked:"),d5=("[reading, then amazed]","He read the label slowly, and then cried out in amazement:"),d6=("[astonished]","He stared at his brochure and said, shocked:"),d8=("[thoughtful, mysterious]","He thought very hard and asked slowly:"),
 e1=("[honest, then excited]","He shook his head, and then had a brilliant idea:"),f1=("[grand, booming]","He held the lamp high in the air and boomed like a king:"),f6=("[confused]","He understood nothing of it and asked, confused:"),f8=("[excited, explaining]","He explained it loudly and happily, and then slowly realised something:"),f9=("[small, embarrassed]","He looked at the lamp in his own hands and said, embarrassed:"),
 g1=("[confused]","He was very confused and said:"),g3=("[quiet, a little sad]","He looked at his feet and said quietly:"),g6=("[delighted]","He suddenly understood and shouted happily:"),g8=("[realising, more and more excited]","His eyes grew bigger and bigger, and he said, more and more excited:"),g9=("[full of wonder]","He looked up at the stars and said, full of wonder:"),g11=("[joyful]","He cheered:"),g13=("[in awe]","He whispered in awe:"),
 h3=("[surprised, then amazed]","He read the label again and gasped in amazement:"),i1=("[soft, shy, hopeful]","He came very close and asked softly and hopefully:"),i2=("[friendly, explaining calmly]","He explained calmly and kindly:"),i3=("[curious, cheerful]","He asked, very curious:"),i4=("[cheerful]","He jumped up and called out happily:"))
def jobs(lang,only):
    k=2 if lang=="nl" else 3
    for l in LINES:
        i,who,text=l[0],l[1],l[k]
        if only and i not in only: continue
        if who=="All":
            for n,(v,tag) in enumerate(CROWD): yield i+f"-{n}",v,"eleven_v4",.3,tag+" "+text,"",3
        elif who=="Both":
            yield i+"-Odette",*VOICE[lang]["Odette"],text,"",7
            v=VOICE[lang]["Wubbo"]; plain=text.split("] ")[1]
            yield i+"-Wubbo",*v,(MOOD[i][0]+" " if v[1]=="eleven_v4" else "")+plain,MOOD[i][1],7
        else:
            v=VOICE[lang][who]
            if who=="Wubbo": m=MOOD.get(i,("","")); text=(m[0]+" "+text if v[1]=="eleven_v4" else text); before=m[1]
            else: before=""
            for s in TAKES: yield i+f"_{s}",*v,text,before,s
def one(j):
    n,v,model,st,text,before,seed=j; out=f"raw/{LANG}/{n}"
    if os.path.exists(out+".mp3"): return 0
    body=dict(text=text,model_id=model,seed=seed,voice_settings=dict(stability=st,similarity_boost=.8,**({"style":.35} if model!="eleven_v4" else {})))
    if model=="eleven_v4": body["language_code"]=LANG
    elif before: body["previous_text"]=before
    for t in range(6):
        try:
            d,c=call("POST",f"/v1/text-to-speech/{v}/with-timestamps",{"output_format":"mp3_44100_128"},body); break
        except RuntimeError as e:
            if t==5 or not any(k in str(e) for k in ("429","409")): print("FAILED",n,str(e)[:250]); return 0
            import time; time.sleep(3)
    open(out+".mp3","wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"],open(out+".json","w")); return c
if __name__=="__main__":
    LANG=sys.argv[1]; TAKES=(1,2); os.makedirs(f"raw/{LANG}",exist_ok=True)
    with ThreadPoolExecutor(3) as p: costs=list(p.map(one,list(jobs(LANG,sys.argv[2:]))))
    print(LANG,"credits",sum(costs),"files",len(costs))
