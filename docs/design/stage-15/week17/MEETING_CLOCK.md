# SOCIAL-1 · Meeting pauses

The [meeting adapter](../../../../runners/drive/cards/week17_meeting_clock.py) connects the two AMI and ICSI word readers to the two pause implementations on one previously bound turn at a time. Its [qualification cases](../../../../tests/test_week17_meeting_clock.py) contain only invented XML.

The caller must establish the side, turn, component fold, context and measurement clock before deriving candidates. Require a separate acoustic annotation covering an entire gap before accepting a silent comparison. Missing competitor coverage or an unknown context excludes the turn. Reject competing speech in the opportunity. A frame that starts exactly at the end lies outside it. Missing and reversed times, noise, punctuation and words outside the turn break adjacency. Keep filled pauses, rushed words and acoustic controls distinct.

The primary reader checks acoustic coverage by indexed lookup on decimal times. The verifier scans the available intervals using rational endpoints. Before any human comparison, verify the upstream joint clock, context keys, coverage of competing speakers, original speaker mapping and contribution floors. The XML alone supplies no silent controls. No source measurement or extra study is authorized by these tests.
