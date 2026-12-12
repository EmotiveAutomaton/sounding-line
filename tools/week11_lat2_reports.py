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
