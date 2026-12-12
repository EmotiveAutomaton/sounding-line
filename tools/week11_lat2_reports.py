"""Prepare the R48 census report from a verified Week 11 native return."""
from collections import Counter

from runners.stage14.common import read
from tools.week11_reports import field, proof, register


def pooled(unit):
    directory, receipt = proof(unit)
    data = read(directory / "execute_SUMMARY.json")
    replay = read(directory / "verify_SUMMARY.json")
    if not replay["matched"] or replay["source_cells"] != len(data["cells"]):
        raise ValueError("Pooled table did not reproduce")
    kind = unit.rsplit("-", 1)[1]
    question, limit = {
        "setting": ("How much stable variation in each feeling tracks setting across the diaries?",
                    "Diary 0014 contributes support counts and descriptive ratings. Its 20 people fall below the 100-person floor for a setting share. Locations, activities and interactions measure different settings."),
        "closing": ("How does each occasion feature relate to each feeling at the next observation?",
                    "The 0056 table lacks a separate connection item. The partial and complete-case models use different exclusions. Diary 0060 measures forgiveness on a daily interval."),
        "trait": ("How do baseline traits relate to the momentary marks in each diary?",
                  "Mark wording, available traits and reliability vary by diary. The four directional readings for 0056 remain descriptive under its source-matched calibration."),
    }[kind]
    rows = []
    for cell in data["cells"]:
        row = {k: v for k, v in cell.items() if k not in ("source", "diary")}
        row["quantity"] = f"{cell['diary']} / {cell['source']} / {cell['quantity']}"
        rows.append(row)
    receipt["aggregate"] = data
    sources = ", ".join("W11-" + source for source in data["source_reports"])
    register(unit, rows, receipt, dict(
        question=question, prediction="The commissioned table is descriptive. Keep the estimate, uncertainty and denominator of each source measure together.",
        source=sources + ".", sample=f"Diaries {', '.join(data['diaries'])}. Each row retains the contributing count and unit from its source.",
        method="Select the registered quantities from the filed aggregate tables, identify the diary and original fit, and independently reconstruct every output cell.",
        verdict="Descriptive table across diaries", basis=f"The table reproduces {len(rows)} numerical entries from {len(data['source_reports'])} source reports. Measures retain their original scales.",
        limit=limit + " Participants recur across measures, so the counts cannot be added.",
        headline=next((r["quantity"] for r in rows if r["lower"] and r["upper"]), rows[0]["quantity"]),
        status="verified aggregate reconstruction", withheld="The table includes the defined source estimates and identifies support limits."))


def census():
    unit = "LAT2-census"
    directory, receipt = proof(unit)
    data = read(directory / "execute_SUMMARY.json")
    sources = data["dispositions"]
    names = [row["source"] for row in sources]
    if len(names) != len(set(names)):
        raise ValueError("A source was counted twice")
    rows = []
    for branch in ("setting", "appraisal", "trait"):
        counts = Counter(row[branch]["state"] for row in sources)
        for state in ("bound", "prior", "unbound", "sealed", "not admitted"):
            rows.append(field(f"{branch} routes recorded as {state}", counts[state], len(sources), unit="source editions"))
    receipt["aggregate"] = data
    register(unit, rows, receipt, dict(
        question="Which diary editions can carry each of the three registered comparisons?",
        prediction="List one downstream unit for each newly bound diary and comparison, largest catalogue first.",
        source="OpenESM field dictionaries, earlier source admissions and the Round 42 archive crosswalk.",
        sample=f"{data['registered_fields']} fields from {data['registered_diaries']} registered diaries. The census covers {len(sources)} reviewed source editions in all.",
        method="Check the occasion, stored category codes, trait scoring and person join against source documentation. Repeat the census in a fresh process.",
        verdict="Source census", basis="Each edition has a separate disposition and reason for each comparison in the aggregate record.",
        limit=data["limit"], headline=rows[0]["quantity"], status="registered source census",
        withheld="All three routing decisions for every reviewed edition are in the aggregate record."))

def empirical(unit):
    directory, receipt = proof(unit)
    data = read(directory / "execute_SUMMARY.json")
    rows, notes = [], []
    def add(name, x, size, lo=None, hi=None, kind="descriptive", obs=""):
        if x is not None:
            rows.append(field(name, x, size, lo if lo is not None else "", hi if hi is not None else "", kind, obs))
    source = "OpenESM " + unit[-4:] + ". Source and comparison definitions are in the Round 42 LAT2 census."
    if "-split-" in unit:
        source += " The field register identifies the eligible momentary feeling items."
        for name in data["registered_feelings"]:
            item = data["ratings"][name]
            n = item["people"]
            add(name+" / observed occasions",item["occasions"],n)
            add(name+" / mean of person means",item.get("mean_person_rating"),n)
            f = item.get("fit",{})
            counts = f.get("counts",{})
            for stat in ("n_people_used","n_cell_pairs","n_ordered_pairs"):
                add(name+" / "+stat,counts.get(stat),n)
            for stat in ("setting_share","var_setting","var_person","var_person_plus_setting","var_occasion"):
                x = f.get(stat)
                if isinstance(x,dict):
                    add(name+" / "+stat,x.get("est"),counts.get("n_people_used",0),x.get("lo"),x.get("hi"))
                elif isinstance(x,(float,int)):
                    add(name+" / "+stat,x,n)
            if item.get("readings"):
                for which, v in item["readings"].items():
                    notes.append(name+" "+which+" "+v["verdict"])
                    sw=f["shuffles"]
                    if which=="setting_bound":
                        crossed=sum(lo is not None and lo>data["margins"][which] for lo in sw["setting_share_lo"])
                    else:
                        crossed=sum(hi is not None and hi<data["margins"][which] for hi in sw["setting_share_hi"])
                    add(name+" / "+which+" shuffled intervals across margin",crossed,n,kind="control",obs=sw["n"])
            else:
                notes.append(name+" descriptive ("+f.get("reason",item["status"])+")")
        question="How much of each feeling's stable person difference depends on the reported setting?"
        predictor="Read setting dominance and person dominance separately, using day halves, the combined-variance guard and the shuffle guard."
        method="Pool rare coded settings across the eligible form. Fit the registered person-by-setting operator for each feeling with 2,000 person bootstraps and up to 200 within-person setting shuffles. Give the contributing counts for each item."
        sample=f"Diary {unit[-4:]}, {len(data['registered_feelings'])} feeling items and {sum(data['setting_counts'].values())} dated prompts with a documented setting. The companion table gives the separate contributing person counts."
        limit=data["source_limit"]+" Floor use and the number of available settings affect the observed-scale share."
        verdict="Descriptive below the support floor" if all(not x.get("readings") for x in data["ratings"].values()) else "Registered setting and person readings by feeling"
        basis=". ".join(notes)+"."
    else:
        f=data["fit"]; tab=f["table"]; corr=f["corrected"]; counts=f["counts"]
        for j,name in enumerate(counts["mark_names"]):
            n=tab["n"][0][j]
            for label,part in (("raw",tab),("corrected",corr)):
                add(name+" / "+label+" Neuroticism association",part["rho"][0][j],n,part["lo"][0][j],part["hi"][0][j])
            for label in ("perm_lo","perm_hi"):
                add(name+" / "+label,tab[label][0][j],n,kind="control",obs=counts["n_perm"])
            rel=f["reliability"];add(name+" / odd-even reliability",rel["est"][j],n,rel["lo"][j],rel["hi"][j])
        for pair in f["pairs"]:
            for which in ("raw","corrected"):
                x=pair[which]
                if x:
                    add(pair["mark"]+" minus "+pair["other"]+" / "+which,x["est"],data["people_with_baseline"],x["lo"],x["hi"])
        for mark, sizes in data["support"].items():
            for name,n in sizes.items():
                add(mark+" / "+name,n,data["source_people"])
        question="How does baseline Neuroticism relate to the registered momentary marks?"
        predictor="File every registered trait cell. On 0056 compare fear and sadness separately with stress. The registered 0010 table is descriptive."
        method="Join the reviewed baseline score by person, retain the registered prompt form and run the cells operator with odd/even study-day reliability, 2,000 person bootstraps and 200 permutations."
        sample=f"Diary {unit[-4:]}, {data['source_people']} source diarists, {data['people_with_baseline']} observed baseline scores and {data['dated_prompts']} dated prompts. Contributing people vary by item."
        limit=("0010 contains five first-period feelings and no need item. The sample came from a clinical trial." if unit.endswith("0010") else "Stress and the two feelings come from the no-interaction activity form. The source-specific calibration precedes any margin reading.")
        verdict="Descriptive trait table";basis=data["decision"] if unit.endswith("0056") else "The registered reading is the five associations with intervals and reliability corrections."
    receipt["aggregate"]=data
    register(unit,rows,receipt,dict(question=question,prediction=predictor,source=source,sample=sample,method=method,
        verdict=verdict,basis=basis,limit=limit,headline=rows[0]["quantity"],status="registered aggregate return",
        withheld="Every defined registered estimate is reported. The dated return identifies undefined cells and their support."))

def control(unit):
    directory, receipt = proof(unit)
    data = read(directory/"execute_SUMMARY.json")
    half = unit.startswith("HLF3-")
    which = data["registered_reading"]
    margin = data["margin"]
    rows, decisions, panels = [], [], {}
    for label, item in data["panels"].items():
        fit = item.get("fit", {})
        counts = fit.get("counts", {})
        size = counts.get("n_people_used", 0)
        lookup = item.get("readings", {}).get(which, {})
        outcome = lookup.get("verdict", item["status"])
        decisions.append(label+" "+outcome)
        panels[label] = dict(status=outcome,reason=lookup.get("reason",fit.get("reason","")),counts=counts)
        rows.append(field(label+" / contributing people",size,item["people"],obs=item["occasions"]))
        for key in ("setting_share","var_person_plus_setting","var_person","var_setting","var_occasion"):
            result = fit.get(key)
            if isinstance(result,dict) and result["est"] is not None:
                rows.append(field(label+" / "+key,result["est"],size,result["lo"] if result["lo"] is not None else "",
                                  result["hi"] if result["hi"] is not None else ""))
            elif isinstance(result,(float,int)):
                rows.append(field(label+" / "+key,result,size))
        shuffled=fit.get("shuffles",{})
        bound="setting_share_lo" if which=="setting_bound" else "setting_share_hi"
        intervals=[x for x in shuffled.get(bound,[]) if x is not None]
        crossed=sum(x>margin if which=="setting_bound" else x<margin for x in intervals)
        rows.append(field(label+" / shuffled intervals across the margin",crossed,len(intervals),
                          kind="control",obs=shuffled.get("n",0),unit="scored shuffles"))
        panels[label].update(scored_shuffles=len(intervals),crossed=crossed,
                            requested_shuffles=shuffled.get("n",0),margin=margin)
    receipt["aggregate"]=dict(parent=data["parent"],mark=data["mark"],reading=which,panels=panels)
    headline=next((row["quantity"] for row in rows if row["quantity"].endswith(" / setting_share")),rows[0]["quantity"])
    register(unit,rows,receipt,dict(question=f"Does the {which} reading for {data['mark']} recur "+("in both participant halves?" if half else "with 2,000 setting shuffles?"),
           prediction=f"Repeat the parent reading at {margin:g} with its original support and variance guards.",
           source=f"OpenESM {data['parent'][-4:]}. Original comparison in W11-{data['parent']}.",
           sample="The table gives contributing people, usable occasions and scored shuffles for each panel.",
           method=("Split by the SHA-256 hash of the provider person key and carry all that person's prompts together. Use 200 within-person shuffles per half."
                   if half else "Extend the within-person setting shuffle to 2,000. Verify that the empirical counts, estimates and bootstrap intervals reproduce the parent."),
           verdict=". ".join(decisions),basis=f"Read {which} at {margin:g} separately for every eligible panel. Below-floor panels supply a description.",
           limit=data["source_limit"]+" These checks reuse the original respondents.",headline=headline,status="registered control",
           withheld="The table carries the defined group estimates and the contributing support."))


def calibration():
    from runners.drive.cards import week11_bundle as bundle
    unit="CAL4-TRC1-0056"
    directory,receipt=proof(unit); d=read(directory/"execute_SUMMARY.json")
    parent,pr=proof("LAT2-cells-0056"); emp=read(parent/"execute_SUMMARY.json")["fit"]
    op=bundle.operator("cells")
    rows=[]; readings=[]; bands=[]
    for j,label in enumerate(d["pairs"]):
        margin=d["margins"][j]
        worlds={r["world"]:r for r in d["worlds"] if r["pair_index"]==j}
        nominal=max(worlds[w]["counts"]["met"]/worlds[w]["worlds"] for w in ("NONE","HALO","EQUAL","SHARED"))
        plant="FEEL_tiny" if j%2==0 else "NEED_tiny"
        sensitivity=worlds[plant]["counts"]["met"]/worlds[plant]["worlds"]
        if margin is not None:
            rows.append(field(label+" / registered margin",margin,d["people"],kind="control"))
        pair=emp["pairs"][j]
        if label!=pair["mark"]+" minus "+pair["other"]:raise ValueError("Empirical pair order differs")
        result=op.verdict(emp,"larger",m=margin,pair=j) if margin is not None else {"verdict":"void"}
        qualified=margin is not None and nominal<=.1 and sensitivity>=.5
        verdict=result["verdict"] if qualified else "descriptive"
        bands.append(dict(pair=label,margin=margin,max_null_rate=nominal,smallest_plant_rate=sensitivity,raw_reading=result,qualified=qualified,reading=verdict))
        readings.append(label+" "+verdict)
        for mode in ("raw","corrected"):
            x=pair[mode]
            if x and x["est"] is not None:
                rows.append(field(label+" / empirical "+mode,x["est"],d["people"],x["lo"] if x["lo"] is not None else "",x["hi"] if x["hi"] is not None else ""))
        for w,r in worlds.items():
            for outcome,count in r["counts"].items():
                rows.append(field(label+" / "+w+" / "+outcome,count/r["worlds"],r["worlds"],kind="control",unit="invented worlds"))
    receipt["aggregate"]=dict(**d,empirical_readings=bands,parent_terminal=pr["terminal_sha256"])
    register(unit,rows,receipt,dict(question="Can diary 0056 distinguish Neuroticism’s associations with fear, sadness and stress?",
           prediction="At each directional margin require a null met rate of at most 0.10 and recovery of at least 0.50 at the smallest directional planting.",
           source="Round 42 pf_cells table 1 and OpenESM 0056 activity-form counts. The empirical estimates come from W11-LAT2-cells-0056.",
           sample=f"{d['people']} people and {d['prompts']} dated prompts define the shape. Each of eleven worlds has twenty repetitions.",
           method="Use the observed item response distributions and masks. For each direction take the larger of 0.05 and the raw and corrected null 95th percentiles. Retain independent world counts and score the earlier empirical pairs.",
           verdict=". ".join(readings),basis="Each directional comparison has its own null and recovery check. The aggregate record gives both rates and the empirical reading.",
           limit=d["limit"],headline=rows[0]["quantity"],status="source-matched calibration",withheld="The table gives the registered rates for all worlds and all defined margins."))
