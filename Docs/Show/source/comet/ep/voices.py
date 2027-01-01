from eleven import call
def get(path,**q): return call('GET',path,q)[0]
def show(tag,**q):
    d=get("/v1/shared-voices",page_size=30,**q)
    print("==",tag,len(d["voices"]))
    for v in d["voices"][:14]:
        print(v["voice_id"],"|",v["name"][:44],"|",v.get("age"),v.get("accent"),v.get("use_case"),v.get("descriptive"),"| uses",v.get("cloned_by_count"),"| notice",v.get("notice_period"),"| rate",v.get("rate"),"|",(v.get("description") or "")[:110].replace("\n"," "))
show("nl female middle",language="nl",gender="female",age="middle_aged",sort="cloned_by_count")
show("nl female old",language="nl",gender="female",age="old")
show("nl female characters",language="nl",gender="female",use_cases="characters_animation")
show("en british female old characters",language="en",gender="female",accent="british",use_cases="characters_animation",sort="cloned_by_count")
show("en german female",language="en",gender="female",accent="german")
