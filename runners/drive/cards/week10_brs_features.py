"""Reconstruct surviving words and attach authenticated writing pauses to their first keystroke.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null,
permuting pauses among the same session's sentence starts preserves its apparent
topic differences. Under the alternative, longer pauses accompany larger shifts. Failure direction: a lower observed topic shift after longer pauses cannot support that prediction; a high shuffle pass rate voids it.
Verdict bands are exhaustive: excessive shuffle passing voids the comparison;
fewer than 100 writers yields a description. Missing original ownership, clocks
or encoder pins hold the input rather than changing the target. Purity retains
the registered sentence-position strata.
"""
import hashlib
import json
import os
from pathlib import Path
import re

import numpy as np
from runners.stage9.coauthor import apply_delta,delta_ops,text_of,units
from runners.stage14.common import atomic,filehash,read
from . import week10_bundle as bundle, week10_gear as gear
from .events_p5 import sentence_bounds
from .timing_p6 import gzread

WORD = re.compile(r"\b\w+(?:['Ã¢â‚¬â„¢]\w+)*\b",re.UNICODE)
INTAKE = "BRS1-intake-ms"
BOUND = "BRS1-boundaries"
PURITY = "BRS1-purity"


def segment(text,owners,eligible):
    offsets=[0]
    for ch in text:
        offsets.append(offsets[-1]+(2 if ord(ch)>0xffff else 1))
    if len(owners)!=offsets[-1]:
        raise ValueError("UTF-16 provenance length differs")
    rows=[]
    for start,stop in sentence_bounds(text):
        words=[]
        for token in WORD.finditer(text,start,stop):
            provenance=owners[offsets[token.start()]:offsets[token.end()]]
            # Zero denotes the initial prompt, negative ordinals a supplied insertion.
            typed=all(i>0 for i in provenance)
            machine=all(i<0 for i in provenance)
            kind=1 if typed else 0 if machine else -1
            span=eligible.get(provenance[0]) if typed else None
            pause=span["interval_seconds"] if span else np.nan
            where=span["location"] if span else ""
            words.append((kind,pause,where,provenance[0]))
        if words:
            rows.append((text[start:stop].strip(),words))
    return rows


def replay(events,timing):
    from .week10_brs1 import eligible
    doc=units(events[0]["currentDoc"])
    owners=[0]*len(doc)
    for ordinal,event in enumerate(events[1:],1):
        delta=event.get("textDelta")
        if delta_ops(delta):
            owner=ordinal if event.get("eventSource")=="user" else -ordinal
            doc,owners,_=apply_delta(doc,owners,delta,insertion_owner=owner)
    text=text_of(doc)
    if hashlib.sha256(text.encode()).hexdigest()!=timing["final_document_sha256"]:
        raise ValueError("Final event replay differs")
    pauses={x["ordinal"]:x for x in timing["intervals"] if eligible(x)}
    return segment(text,owners,pauses)


def fixture():
    text="A tiny cat sat down. A small dog got up."
    tags=list(range(1,len(text)+1))
    pos=text.index("A small")+1
    rows=segment(text,tags,{pos:dict(location="before_sentence",interval_seconds=.75)})
    assert len(rows)==2 and all(len(words)==5 for _,words in rows)
    assert rows[1][1][0][:3]==(1,.75,"before_sentence")
    assert segment("A\U0001f4a1 word.",[0,0,0,0,7,8,9,10,11],{})[0][1][1][0]==1
    return dict(word_alignment=True,original_timing=True,astral_offset=True)


def encode_fn():
    from .week10_brs1 import MODEL
    from runners.drive.content_features_v2 import token_view
    os.environ["HF_HUB_OFFLINE"]="1"
    os.environ["TRANSFORMERS_OFFLINE"]="1"
    import torch
    from transformers import AutoModel,AutoTokenizer
    torch.set_num_threads(1)
    path=Path(read(MODEL)["path"])
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False,use_fast=True)
    model=AutoModel.from_pretrained(path,local_files_only=True,trust_remote_code=False).to("cpu").eval()
    def encode(sentences):
        ids=[token_view(tok,t,"suggestion")[0] for t in sentences]
        result=[]
        for start in range(0,len(ids),32):
            batch=tok.pad({"input_ids":ids[start:start+32]},padding=True,return_tensors="pt")
            with torch.inference_mode():
                v=model(**batch).last_hidden_state
                m=batch["attention_mask"].unsqueeze(-1)
                avg=(v*m).sum(1)/m.sum(1)
                result.extend(torch.nn.functional.normalize(avg,dim=1).numpy())
        vectors=np.asarray(result,dtype=np.float32)
        if vectors.shape!=(len(sentences),384) or not np.isfinite(vectors).all():
            raise ValueError("Invalid CPU sentence vectors")
        return vectors
    return encode


def eligible_boundary_sentence(tokens, minimum_words):
    return len(tokens) >= minimum_words and 2 * sum(t[0] == 1 for t in tokens) >= len(tokens)


def boundary_run(directory, minimum_words=5):
    from .week10_brs1 import bindings
    from sklearn.cluster import KMeans
    src,_=bindings()
    idx=read(src["preparation_index"])
    meta={r["session"]:r for r in read(src["raw_roster"])}
    codes={w:i for i,w in enumerate(sorted({r["writer"] for r in idx}))}
    encoder=encode_fn()
    all_vec=[];words=[];boundaries=[]
    ns=0
    for j,item in enumerate(idx):
        prepared=src["preparation_index"].parent/item["file"]
        if filehash(prepared)!=item["sha256"]:
            raise ValueError("Prepared timing changed")
        timing=gzread(prepared)
        raw=gear.REPO/meta[item["session"]]["path"]
        if filehash(raw)!=timing["raw_sha256"] or item["writer"]!=timing["writer"]:
            raise ValueError("Original writing input differs")
        events=[json.loads(line) for line in raw.read_text("utf8").splitlines()]
        spans=replay(events,timing)
        if not spans:
            continue
        vec=encoder([text for text,_ in spans])
        centered=vec-vec.mean(axis=0)
        writer=codes[item["writer"]]
        previous_ok=False
        for k,(_,tokens) in enumerate(spans):
            ok=eligible_boundary_sentence(tokens, minimum_words)
            for wi,(kind,pause,where,_) in enumerate(tokens):
                # Initial prompt and mixed-origin words cannot support an authored burst.
                words.append((j,writer,ns+k if kind>=0 else -1,wi==0,kind==1,pause))
            kind,pause,where,_=tokens[0]
            if previous_ok and ok and kind==1 and where=="before_sentence" and np.isfinite(pause):
                denom=np.linalg.norm(centered[k-1])*np.linalg.norm(centered[k])
                if denom>0:
                    boundaries.append((j,writer,pause,1-float(np.dot(centered[k-1],centered[k])/denom)))
            previous_ok=ok
        all_vec.append(vec);ns+=len(spans)
        if j%10==0:
            atomic(directory/"SOURCE_PROGRESS.json",dict(processed=j+1,sentences=ns))
    if minimum_words == 5:
        vec=np.vstack(all_vec)
        labels=KMeans(n_clusters=8,random_state=41,n_init=10).fit_predict(vec)
        w=np.asarray(words)
        sent=w[:,2].astype(int)
        topics=np.full(len(w),-1,dtype=np.int16);good=sent>=0;topics[good]=labels[sent[good]]
        np.savez_compressed(directory/"PURSUIT_INPUTS.npz",session=w[:,0].astype(int),writer=w[:,1].astype(int),
                first=w[:,3].astype(bool),own=w[:,4].astype(bool),pause=w[:,5],topic=topics)
    b=np.asarray(boundaries).reshape(-1,4)
    op=bundle.operator("bursts")
    res=op.boundaries(b[:,0],b[:,1],b[:,2],b[:,3],m=.03,B=2000,n_shuffle=200,seed=41)
    res.pop("session_rho",None)
    return res


def run(unit,directory):
    if unit==BOUND:
        res=boundary_run(directory)
    else:
        op=bundle.operator("bursts")
        path=gear.ROOT/BOUND/"PURSUIT_INPUTS.npz"
        if filehash(path)!=read(path.parent/"COMPLETE.json")["results"][path.name]:
            raise ValueError("Word-clock binding differs")
        with np.load(path,allow_pickle=False) as w:
            res=op.purity(w["session"],w["writer"],w["pause"],w["topic"],w["own"],
                          word_first=w["first"],reference="strata",threshold=2.,B=2000,n_shuffle=200,seed=41)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,reading="description",result=res,
          limit="61 writers. A longer pause before a topic change also fits planning. Only surviving word onsets with registered timing are attributed."))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    saved=read(path)
    if saved["unit"]!=unit or saved["reading"]!="description":
        raise ValueError("Unverified BRS1 return")
    files=[path]
    if unit==BOUND:
        files.append(directory/"PURSUIT_INPUTS.npz")
    return {p.name:filehash(p) for p in files}
