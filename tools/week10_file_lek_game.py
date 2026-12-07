"""File the common game-rate profile at each registered actual-play prefix."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.week10_file_block6 import record, register, reports, row


def file_unit():
    unit = "LEK1-game"
    path, data = record(unit)
    rows = []
    for k, panel in data["panels"].items():
        label = k + "-play prefix / "
        n = panel["contributing"]
        rows.append(row(label+"source players",panel["players"],panel["players"],kind="support",unit="players"))
        rows.append(row(label+"eligible players",n,panel["players"],kind="support",unit="players"))
        rows.append(row(label+"fraction of ratings at zero",panel["floor_share"],panel["ratings"],unit="ratings"))
        if panel["void"]:
            continue
        if len(panel["best_grid"]) == 1:
            rows.append(row(label+"best fading rate",panel["best_grid"][0],n,*panel["best_interval"],unit="players"))
        for p in panel["profile"]:
            rows.append(row(label+f"held-out skill at rate {p['rate']:.1f}",p["skill"],n,p["lo"],p["hi"],unit="players"))
    register(unit,path,dict(question="Which fading rate predicts a returning player's ratings on other plays?",
        prediction="A fading rate strictly between zero and one predicts better than either endpoint.",
        source="The Great Brain Experiment, Rutledge et al. (2014), A computational and neural model of momentary subjective well-being. The original published model estimated a fading factor for recent rewards.",
        sample="At one, two and four complete plays the rosters contained 13,628, 12,451 and 2,740 players. Across the grid, 12,371 and 2,740 had informative fits in both halves at two and four plays respectively.",
        method="Sum signed reward surprises between ratings and reset the carry at each play. Fit each player's baseline and sensitivity on odd plays and predict even plays, then reverse them. Skill is one minus squared prediction error divided by the error of the player's training mean. Fit one rate for both signs on eleven grid points. Resample whole players 2,000 times.",
        verdict="interior predictive optimum in both repeat-play comparisons",
        basis="At two plays the best common fading rate was 0.3 [0.3, 0.4]. At four plays it was 0.4 [0.3, 0.5]. A single play supplies no held-out comparison.",
        limit="These intervals describe a common predictive rate. Smoothing can improve predictions. The study does not establish each player's own rate or separate positive and negative reward histories.",
        withheld="The full held-out skill grid, support counts and floor shares are filed. Individual game histories stay in the job.",
        headline="4-play prefix / best fading rate"),rows)


if __name__=="__main__":
    file_unit()
    reports.build()
    reports.build(check=True)
