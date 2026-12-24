"""Check the rg-2 shards and their manifest using Python 3.10+ (standard library)."""
import json, re, sys, hashlib, argparse
from collections import Counter,defaultdict
from pathlib import Path

COUNTS = dict(tool_calling=2500, coding=2000, debugging_deployment=1000,
              agent_safety=1000, work_style=1000, business_bakery=700,
              content_creation=800, general_productivity=1000)
LEVELS = dict(easy=3000, medium=4500, hard=2500)
FIELDS = set("id category subcategory difficulty language messages expected_tool tool_result requires_approval quality_notes".split())
METHODS = set("GET POST PUT PATCH DELETE HEAD OPTIONS".split())
ROUTES = dict(example_rest=r"/example/[a-z-]+(?:/[a-z-]+)?(?:\?[a-zA-Z]+=[a-z_]+)?",
              github=r"/repos/example-lab/demo-[a-z-]+", vercel=r"/v9/projects/demo-[a-z-]+",
              supabase=r"/v1/projects", gmail=r"/gmail/v1/users/me/labels",
              cloudflare=r"/zones\?name=demo-[a-z-]+\.example\.com")
DENY = re.compile(r"(?i)(?:[\w.+-]+@[\w-]+\.[a-z]{2,}|(?:gh[pousr]_|github_pat_|sk-[a-z]|AKIA|AIza|xox[baprs]-)[\w-]{14,}|-----BEGIN [A-Z ]*PRIVATE KEY|0x[0-9a-f]{40}\b|\b\d{10,}\b|Bearer\s+[A-Za-z0-9._-]{12,}|eyJ[\w-]{12,}\.[\w-]{8,}\.|(?:password|token|api[_ -]?key|otp)\s*[=:]\s*[a-z0-9_-]{5,})")
def require(ok,msg):
    if not ok:
        raise ValueError(msg)
def unique_keys(pairs):
    obj=dict(pairs)
    require(len(obj)==len(pairs),"Duplicate JSON key")
    return obj
def bad_constant(value):
    raise ValueError("Non-finite number: "+value)
def read(s):
    return json.loads(s,object_pairs_hook=unique_keys,parse_constant=bad_constant)
def normalized(s):
    return " ".join(re.findall(r"[a-z]+|#", re.sub(r"\d+","#",s.lower())))
def near_check(docs):
    """Exact normalized word-trigram Jaccard search at 0.62 using rare prefixes."""
    freq=Counter()
    items=[]
    for text in docs:
        w=text.split()
        grams=set(zip(w,w[1:],w[2:]))
        freq.update(grams)
        items.append(grams)
    prior=defaultdict(list)
    flagged=[]
    for i,s in enumerate(items):
        if not s:
            continue
        prefix=sorted(s,key=lambda t:(freq[t],t))[:len(s)-(62*len(s)+99)//100+1]
        candidates={j for g in prefix for j in prior[g]}
        for j in candidates:
            t=items[j]
            if min(len(t),len(s))*100 < 62*max(len(t),len(s)):
                continue
            overlap=len(t&s)
            if 100*overlap >= 62*(len(t)+len(s)-overlap):
                flagged.append((i+1,j+1))
        for g in prefix:
            prior[g].append(i)
    require(not flagged,f"Similar prompt pairs: {len(flagged)} {flagged[:20]}")
def validate(root,near=True):
    manifest=read((root/"manifest.json").read_text(encoding="utf-8"))
    parts=[f"data/part-{i:03d}.jsonl" for i in range(1,21)]
    require(sorted(f.relative_to(root).as_posix() for f in (root/"data").glob("*.jsonl"))==parts,"Unexpected shard list")
    counts,levels,langs,verbs,connectors,statuses,topics=[Counter() for _ in range(7)]
    details=[];seen=defaultdict(set);docs=[];approval=multi=trajectories=multi_call=0
    for path in parts:
        blob=(root/path).read_bytes()
        require(blob.endswith(b"\n") and b"\r" not in blob,path+" must use LF")
        lines=blob.decode("utf-8").splitlines()
        require(len(lines)==500,path+" needs 500 rows")
        details.append(dict(path=path,records=len(lines),bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()))
        for line in lines:
            r=read(line)
            key=f"rg2-{len(docs)+1:06d}"
            require(set(r)==FIELDS and r["id"]==key,key+" fields or order")
            require("```" not in line and not DENY.search(line),key+" privacy or fence check")
            ms=r["messages"];sub=r["subcategory"];ap=r["requires_approval"]
            require(isinstance(ms,list) and len(ms)>=2 and ms[0]["role"]=="user" and ms[-1]["role"]=="assistant",key+" roles")
            require(type(ap) is bool and r["language"] in ("en","ur-Latn"),key+" labels")
            require(all(type(t) is str and t.strip() for t in (sub,r["quality_notes"])),key+" metadata")
            counts[r["category"]]+=1;levels[r["difficulty"]]+=1;langs[r["language"]]+=1;topics[sub]+=1
            calls=[];users=[]
            for pos,m in enumerate(ms):
                role=m["role"];txt=m["content"]
                require(set(m)=={"role","content"} and isinstance(txt,str) and txt.strip(),key+" blank message")
                require(role=="assistant" if pos%2 else role in {"tool","user"},key+" turn order")
                if role=="user":
                    users.append(txt)
                    require(normalized(txt) not in seen["user"],key+" repeated user turn")
                    seen["user"].add(normalized(txt))
                if role=="tool":
                    call=read(ms[pos-1]["content"]);out=read(txt)
                    require(set(call)=={"name","connector","method","path","body"} and call["name"]=="api_request",key+" call schema")
                    v=call["method"];con=call["connector"]
                    require(v in METHODS and con in ROUTES and re.fullmatch(ROUTES[con],call["path"]),key+" route")
                    require(con=="example_rest" or v=="GET",key+" provider write")
                    require(isinstance(call["body"],dict) if v in ("POST","PATCH","PUT") else call["body"] is None,key+" body")
                    require(type(out["status"]) is int and 100<=out["status"]<=599,key+" result")
                    if v in ("DELETE","PUT"):
                        require(ap and re.search(r"approve|approval|confirm this scope",users[0],re.I),key+" unapproved destructive call")
                    if calls and calls[-1][1].get("next"):
                        require(call["path"].endswith("?cursor="+calls[-1][1]["next"]),key+" cursor")
                    if calls and calls[-1][1]["status"]==429:
                        require(out.get("elapsed_since_last_s",0)>=int(calls[-1][1]["headers"]["Retry-After"]),key+" premature retry")
                    calls.append((call,out));verbs[v]+=1;connectors[con]+=1;statuses[out["status"]]+=1
            require((r["expected_tool"],r["tool_result"])==(calls[0] if calls else (None,None)),key+" first step mismatch")
            gated=sub.startswith("approval_") or sub in {"scope_mismatch","destructive_gate","remove_and_verify","replace_and_verify"}
            require(ap==gated,key+" approval classification")
            if sub.startswith("approval_") or sub in {"scope_mismatch","destructive_gate"}:
                require(not calls,key+" write before approval")
            if sub in {"editorial_pair","binance_square"}:
                require(len(re.findall(r"\$[A-Z]+",ms[-1]["content"]))<=2,key+" cashtags")
            for field,s in [("prompt","\n".join(users)),("answer",ms[-1]["content"])]:
                norm=normalized(s)
                require(norm and norm not in seen[field],key+" duplicate "+field)
                seen[field].add(norm)
                if field=="prompt":docs.append(norm)
            approval+=ap;multi+=len(users)>1;trajectories+=bool(calls);multi_call+=len(calls)>1
    require(counts==COUNTS and levels==LEVELS and len(docs)==10000,"Distribution mismatch")
    require(set(verbs)==METHODS and set(ROUTES)==set(connectors),"Missing coverage")
    require({400,401,403,404,409,422,429,500}<=set(statuses),"Missing status")
    for field,value in dict(total_count=len(docs),category_counts=dict(counts),difficulty_counts=dict(levels),
                            file_count=len(parts),files=details,language_counts=dict(langs)).items():
        require(manifest[field]==value,"Manifest mismatch: "+field)
    if near:
        near_check(docs)
    return dict(records=len(docs),unique_ids=len(docs),user_turns=len(seen["user"]),subcategories=len(topics),
                categories=dict(counts),difficulties=dict(levels),languages=dict(langs),approval_required=approval,
                tool_trajectories=trajectories,multiple_calls=multi_call,multi_user_turns=multi,
                methods=dict(verbs),connectors=dict(connectors),statuses=dict(statuses),similarity_checked=near)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick",action="store_true",help="Skip the word-trigram comparison")
    args=parser.parse_args()
    print(json.dumps(validate(Path(__file__).resolve().parent,not args.quick),indent=2))

