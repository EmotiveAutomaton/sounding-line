"""TRN3. TOP1 writers, base vectors and the TP157 atlas of reader marks.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS sections 3 to 5, on
controls, held-out writers and interpreting the direction of failure.
Under the null, permuting whole writers preserves the marginal shares and
trait correlations, so apparent pair advantages should lie in the band's
chance range. Under the alternative, correctly paired traits exceed the
other four cells in the same row. Failure direction: a common factor or a
wrong pairing reduces the contrast; a positive raw diagonal alone cannot
pass. The exhaustive verdict bands follow TRN1: a shuffle pass rate above one tenth voids
the reading; a positive interval above the permutation band meets the rule;
an upper interval below the calibrated margin misses it when the margin
applies; remaining readings are undecided. Undefined comparisons are void.
The five paired-minus-other contrasts, aggregate diagonal,
writer intervals and permutation controls use TRN1's operator and forms.
A shared factor alone need not distinguish the five pairings. The planted
writer fixture requires all five links. The seven suppressed region profiles
remain missing for the four reader marks. Stress uses the region's mean worry.
"""
from base64 import b85decode
import hashlib
import json
import zlib

import numpy as np
import op_trait_need as op
from runners.drive.sealed import week10_trn1 as parent
from week6_sealed_support_v1 import SealedFailure

ATLAS_HASH = "97a6df0fd85de8d00ac0b0e7279250bdcb3ba61614b2950b725c0f71d4e41736"
BASE_FILES = {
    "models/base/config.json": "953f9c0d463486b10a6871cc2fd59f223b2c70184f49815e7efbcab5d8908b41",
    "models/base/model.safetensors": "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db",
    "models/base/tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
}


def released_atlas(config):
    # The parent also rehashes every mounted payload file before use.
    if any(config["payload"].get(name) != pin for name, pin in BASE_FILES.items()):
        raise SealedFailure(22, "Different base encoder")
    raw = zlib.decompress(b85decode(config["atlas"]))
    if hashlib.sha256(raw).hexdigest() != ATLAS_HASH:
        raise SealedFailure(13, "Atlas pin differs")
    atlas = json.loads(raw)
    if atlas["encoder"] != "Q57 frozen Q20 base encoder" or atlas["dimensions"] != 384:
        raise SealedFailure(22, "Different atlas space")
    centres, profiles = [], []
    for region in atlas["regions"]:
        shares = region["shares"]["all"]
        centres.append(region["centre"])
        profiles.append([shares["competence"], region["meanWorry"], shares["respect"],
                         shares["belonging"], shares["meaning"]])
    centres = np.asarray(centres, dtype=float)
    profiles = np.asarray(profiles, dtype=float)
    low = np.array([r["validMarks"] < 200 for r in atlas["regions"]])
    marks = profiles[:, [0, 2, 3, 4]]
    if (centres.shape != (256, 384) or profiles.shape != (256, 5)
            or not np.isfinite(centres).all() or not np.isfinite(profiles[:, 1]).all()
            or low.sum() != 7 or not np.isnan(marks[low]).all()
            or not ((marks[~low] >= 0) & (marks[~low] <= 1)).all()):
        raise SealedFailure(22, "Registered external profiles differ")
    return centres, profiles


def invented():
    # Build outside profiles from the toy generator's latent topics. No
    # invented writer's observed marks enter the fitted profiles.
    seed = 4101
    rng = np.random.default_rng(seed)
    centres = 2 * rng.standard_normal((32, 16))
    profiles = rng.standard_normal((32, 5))
    vectors, people, traits, _ = op._toy(np.random.default_rng(seed), 96, 100, 32, 16,
                                         5, 0.95, rel=0.95)
    centres = np.pad(np.repeat(centres, 8, axis=0), ((0, 0), (0, 368)))
    profiles = np.repeat(profiles, 8, axis=0)
    profiles[:7, [0, 2, 3, 4]] = np.nan
    return np.pad(vectors, ((0, 0), (0, 368))), people, traits, (centres, profiles)


def run(root, out, config):
    atlas = released_atlas(config)

    def fit(vectors, people, traits, fixture_atlas):
        if (traits.shape != (len(np.unique(people)), 5) or not np.isfinite(traits).all()
                or not np.all(np.bincount(people) == 100)):
            raise SealedFailure(12, "Incomplete registered writers")
        base = vectors[:, :384]
        if base.shape[1] != 384 or not np.isfinite(base).all():
            raise SealedFailure(12, "Incomplete base vectors")
        result = op.run(base, people, traits, atlas=fixture_atlas if config["fixture"] else atlas,
                        pairing=tuple(range(5)), k=32, direct=False, B=2000,
                        n_perm=200, n_shuffle=200, seed=41)
        if result["void"]:
            raise SealedFailure(12, "Registered topic comparison unavailable")
        topic = result["topic"]
        if config["fixture"] and (topic["contrast_all_lo"] <= 0 or any(
                row["estimate"] <= row["rotation_upper"] for row in topic["release5"])):
            raise SealedFailure(14, "Invented atlas diagonal not recovered")
        return topic

    parent.run(root, out, config, fit=fit, project=lambda *_: None, example=invented)
