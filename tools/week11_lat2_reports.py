"""Prepare the R48 census report from a verified Week 11 native return."""
from collections import Counter

from runners.stage14.common import read
from tools.week11_reports import field, proof, register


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
