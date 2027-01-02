"""W only. Chawla et al. (2021) and Cornell ConvoKit CaSiNo v1, CC BY 4.0.
Join only provider metadata. See SPECIFICITY_LINKED.md for attribution.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, repeated speakers with shared
shocks can look like independent evidence and inflate false positives. Under
the alternative, missing or reversed roles can hide the planted reversal.
The failure direction is false precision from split links or attenuation from
signing unknown orientations. Exact joins and intact paired exclusions must
agree under both models. A single group has zero resampling variation.
Verdict bands per arm, exhaustive: reject any key inconsistency. Hold on
insufficient structural support. A verified join cannot admit a human fit.
"""
from collections import Counter, defaultdict
import hashlib
from io import BytesIO
import json
import urllib.request
from zipfile import ZipFile

from . import week18_specificity_linkage as links
from . import week18_specificity_repair as repair
from .week18_companion_queue import w, source, sha, read, need

URL = 'https://zissou.infosci.cornell.edu/convokit/datasets/casino-corpus/casino-corpus.zip'
DIGEST = '71448281f192ffcecfa05877e0aecb0b2f7c68db763b8cf8dc5f9d1010ece387'
SEATS = links.SEATS
CODES = {'prosocial': 1, 'proself': -1, 'unclassified': None}
ORIGINAL = '4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab'
PRIVATE = w.STORE / 'prerequisites-20261228'


def receipts():
    pins = {}
    for suffix, folder in [('bridge', 'W18-CASINO-BRIDGE'), ('specificity', 'W18-EXT-SPECIFICITY')]:
        pin = PRIVATE / (suffix + '-readback.json')
        local = read(pin)
        base = w.b.under(w.b.root(), source.BASE + folder)
        need(local['folder'] == folder and not local['admitted'] and not local['release']
             and sha(base / 'READY.json') == local['registered']
             and set(local['checked']) == {'RETURN.md', 'EVIDENCE.json'}
             and all(sha(base / name) == dig for name, dig in local['checked'].items()),
             'Archive record differs')
        pins[suffix] = sha(pin)
        detail = read(base / 'EVIDENCE.json')
        if suffix == 'bridge':
            public = detail['public_evidence']
        else:
            need(detail['recalibration_required'] and not detail['history_complete']
                 and not detail['qualified_validation_located'], 'New validation needs review')
    checks = public['checks']
    need(public['url'] == URL and public['archive_bytes'] == 875020
         and public['svo_study_coding'] == CODES and checks['archive_sha256'] == DIGEST
         and checks['original_sha256'] == ORIGINAL and checks['has_repeated_speakers']
         and public['data_license'] == 'CC BY 4.0', 'Edition or scope')
    return pins, checks['files']


def provider(digests):
    """Do not extract a ZIP or retain an utterance or actual speaker key."""
    with urllib.request.urlopen(URL, timeout=45) as response:
        need(response.geturl() == URL, 'Unexpected source')
        payload = response.read(875021)
    need(len(payload) == 875020 and hashlib.sha256(payload).hexdigest() == DIGEST, 'Source drift')
    with ZipFile(BytesIO(payload)) as z:
        prefix = 'casino-corpus/'
        expected = {prefix + name for name in digests} | {prefix}
        need(set(z.namelist()) == expected and len(z.namelist()) == len(expected), 'Member drift')
        for name, digest in digests.items():
            need(hashlib.sha256(z.read(prefix + name)).hexdigest() == digest, 'Member mismatch')
        def entries(name):
            return {k: row['meta'] for k, row in json.loads(z.read(prefix + name)).items()}
        conv = {k: v['dialogue_id'] for k, v in entries('conversations.json').items()}
        people = {p: v['personality']['svo'] for p, v in entries('speakers.json').items()}
        by_seat, by_turn = defaultdict(set), defaultdict(list)
        with z.open(prefix + 'utterances.jsonl') as lines:
            for line in lines:
                row = json.loads(line)
                ident = conv[row['conversation_id']]
                worker = row['speaker']
                meta = row['meta']
                seat = meta['speaker_internal_id']
                need(worker == meta['speaker_id'] and worker in people and seat in SEATS,
                     'Non-provider speaker or role')
                by_seat[ident, seat].add(worker)
                by_turn[ident].append((seat, worker))
    need(all(type(k) is int and k >= 0 for k in conv.values())
         and len(set(conv.values())) == len(conv) and set(conv.values()) == set(by_turn)
         and all(len(group) == 1 for group in by_seat.values()), 'Conversation or seat ambiguity')
    return people, {k: next(iter(v)) for k, v in by_seat.items()}, by_turn


def subset(order, mapping, signs, volumes):
    first, second, repeated = links.layout(order, mapping.items(), ())
    need(repeated and len(volumes) == len(first) and set(mapping.values()) == set(signs)
         and all(v in CODES for v in signs.values()), 'Coverage or label mismatch')
    by_key = dict(zip(sorted(order), second[::2]))
    need([by_key[k] for k in order] == list(first[::2]), 'Group reconstruction mismatch')
    keep = [k for k in order if all(CODES[signs[mapping[k, s]]] is not None for s in SEATS)]
    keep_set = set(keep)
    # Independently build the paired restriction in sorted order.
    omit = {k for (k, seat), worker in mapping.items() if signs[worker] == 'unclassified'}
    need(sorted(keep) == sorted(set(order) - omit), 'Asymmetric exclusion')
    active = sorted({by_key[k] for k in keep})
    group = {k: i for i, k in enumerate(active)}
    components = [group[by_key[k]] for k in keep for _ in SEATS]
    turns = [v for k, v in zip((k for k in order for _ in SEATS), volumes) if k in keep_set]
    workers = [mapping[k, s] for k in keep for s in SEATS]
    # A temporary numbering is enough to simulate one exposure per speaker.
    # Neither this numbering nor the provider keys leave memory.
    codes = {v: i for i, v in enumerate(dict.fromkeys(workers))}
    indices = [codes[v] for v in workers]
    assigned = set(zip(indices, components))
    need(len(assigned) == len(codes) and len(indices) == len(turns) == len(components)
         and components[::2] == components[1::2] and all(v > 0 for v in turns),
         'Split component or missing volume')
    supported = (len(active) > 1 and set(signs[v] for v in workers) == {'prosocial', 'proself'}
                 and max(turns, default=0) > 1)
    # Store only aggregate structural diagnostics, including a digest for rebind.
    token = hashlib.sha256(json.dumps([components, indices, turns],
                                      separators=(',', ':')).encode()).hexdigest()
    info = dict(verified=True, study='SPECIFICITY', human_fold=False, release=False,
                supported=supported, dialogues=len(order), retained=len(keep),
                groups=len(active), speakers=len(codes), units=len(turns), layout=token,
                paired_omissions=len(omit), largest=max(Counter(components).values(), default=0))
    return info, (turns, components, indices)


def bind():
    _, digests = receipts()
    original = source.checked('SPECIFICITY')
    need(sha(original) == ORIGINAL, 'Original drift')
    previous = read(repair.Study().out / 'BIND.json')
    need(repair.fixed_bind() == previous, 'Opportunity reconstruction')
    people, mapping, by_turn = provider(digests)
    order, corroboration = [], {}
    rows = w.b.load(original)
    for row in rows:
        k = row['dialogue_id']
        order.append(k)
        need(set(row['participant_info']) == set(SEATS)
             and len(row['chat_logs']) == len(by_turn[k]), 'Coverage')
        for turn, (role, worker) in zip(row['chat_logs'], by_turn[k]):
            need(role == turn['id'] and corroboration.setdefault((k, role), worker) == worker,
                 'Different turn sequence')
        for s in SEATS:
            need(row['participant_info'][s]['personality']['svo'] == people[mapping[k, s]],
                 'Orientation mismatch')
    need(len(order) == 1030 and 0 in order and mapping == corroboration
         and set(by_turn) == set(order) and sha(original) == ORIGINAL, 'Different edition')
    return subset(order, mapping, people, previous['turns'])


def fixture():
    links.fixture()
    order = [3, 0, 8, 1, 2]
    pairs = [(1, 2), (2, 3), (3, 4), (4, 5), (6, 7)]
    mapping = {(k, s): v for k, pair in zip(order, pairs) for s, v in zip(SEATS, pair)}
    signs = {v: ('prosocial' if v % 2 else 'proself') for v in range(1, 8)}
    signs[3] = 'unclassified'
    info, (turns, groups, _) = subset(order, mapping, signs, list(range(1, 11)))
    need(info['supported'] and info['paired_omissions'] == 2
         and turns == [1, 2, 7, 8, 9, 10] and groups == [0, 0, 0, 0, 1, 1],
         'An omitted bridge split the graph')
    signs[6] = 'unclassified'
    need(not subset(order, mapping, signs, [2]*10)[0]['supported'], 'One group accepted')
    return True
