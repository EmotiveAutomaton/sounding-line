"""Owner-ratified event delivery and resettable six-hour inactivity fallback."""
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import codex_watch as watch
from codex_common import database, get, put
from runners.drive import calendar_20261107_week5_event_idle as calendar

OWNER = '01a0735d-fef3-7ce2-aaee-5f0029701cca'


def setup(tmp_path):
    repo = tmp_path / 'repo'
    state = repo / '.agent-state'
    with database(state) as db:
        put(db, 'owner', OWNER)
        put(db, 'owner_phase', 'idle')
        put(db, 'owner_seen', 100)
        put(db, 'last_fallback', 100)
    cfg = dict(codex='codex', paths=[], wake_mode='events_and_idle',
               fallback_seconds=14400, owner_idle_seconds=21600, routine_interval_seconds=0, transition_only=False)
    return repo, state, cfg


def test_six_hours_not_four_and_rearms_from_attention(tmp_path):
    repo, state, cfg = setup(tmp_path)
    for at in (3700, 14500, 21700 - 1):
        assert watch.scan(cfg, repo=repo, state=state, now=at) == []
    events = watch.scan(cfg, repo=repo, state=state, now=21700)
    assert len(events) == 1
    assert watch.scan(cfg, repo=repo, state=state, now=21701) == []
    watch.acknowledge(events[0], state=state, now=22000)
    assert watch.scan(cfg, repo=repo, state=state, now=43599) == []
    assert len(watch.scan(cfg, repo=repo, state=state, now=43600)) == 1


def test_conditional_fallback_uses_current_roster_and_preserves_earlier_events(tmp_path):
    repo, state, cfg = setup(tmp_path)
    cfg.update(owner_idle_seconds=10800, owner_idle_requires_work=True)
    scan = lambda at: watch.scan(cfg, repo=repo, state=state, now=at)
    path = state / 'work-coverage.json'
    row = dict(host='local', card='next', evidence='receipt', review_by='2030-01-01T00:00:00Z')
    roster = dict(owner=OWNER, active=True, until='2030-01-01T00:00:00Z', work=[])

    def cover(status):
        path.write_text(json.dumps(dict(roster, work=[dict(row, state=status)])), encoding='utf8')

    assert scan(10900) == []
    for status in ('closed', 'waiting'):
        cover(status)
        assert scan(10900) == []
    cover('running')
    watch.schedule(20000, 'check expected handoff', state=state, now=100)
    assert scan(10899) == []
    assert len(scan(10900)) == 1
    cover('closed')
    assert len(scan(20100)) == 1  # the explicit handoff is due even with a closed roster
    assert watch.urgent({'path': 'run/COMPLETE.json'}, cfg)


def test_three_hour_fallback_coalesces_until_handled(tmp_path):
    repo, state, cfg = setup(tmp_path)
    cfg.update(owner_idle_seconds=10800, owner_idle_requires_work=True)
    (state/'work-coverage.json').write_text(json.dumps(dict(owner=OWNER, active=True,
        until='2030-01-01T00:00:00Z', work=[dict(card='next', host='local', state='build')])))
    assert len(watch.scan(cfg, repo=repo, state=state, now=10900)) == 1
    assert watch.scan(cfg, repo=repo, state=state, now=21700) == []


def test_owner_activity_resets_idle_and_fixed_health_is_disabled(tmp_path):
    repo, state, cfg = setup(tmp_path)
    with database(state) as db:
        put(db, 'owner_seen', 14000)
        put(db, 'health_schedule', dict(owner=OWNER, due=1, interval_seconds=21600))
    assert watch.scan(cfg, repo=repo, state=state, now=14500) == []
    assert watch.scan(cfg, repo=repo, state=state, now=35599) == []
    assert len(watch.scan(cfg, repo=repo, state=state, now=35600)) == 1


def test_terminal_event_delivery_does_not_wait_for_idle(tmp_path):
    repo, state, cfg = setup(tmp_path)
    with database(state) as db:
        event = watch.add_event(db, 'run/COMPLETE.json', 'digest', 101)
    def queued(args, **kwargs):
        return subprocess.CompletedProcess(args, 0,
            f'Queued message 01234567-89ab-cdef-0123-456789abcdef for thread {OWNER}.\n', '')
    assert watch.deliver(cfg, repo=repo, state=state, now=102, runner=queued) == 'queued'
    assert watch.status(state)['events'][0]['id'] == event


def test_calendar_retains_milestones_without_installing_deadlines(tmp_path, monkeypatch):
    repo, state, cfg = setup(tmp_path)
    config = state / 'watch.json'
    config.write_text(json.dumps(cfg), encoding='utf8')
    monkeypatch.setattr(calendar, 'REPO', repo)
    at = calendar.MILESTONES[0][1]
    root = repo / 'calendar'
    assert calendar.tick(root, config, at) == [calendar.MILESTONES[0][0]]
    assert calendar.tick(root, config, at) == []
    assert calendar.ensure_build_wake(at) == 'events_and_four_hour_idle'
    with database(state) as db:
        assert get(db, 'wake_plan') is None
    cfg['transition_only'] = True
    config.write_text(json.dumps(cfg), encoding='utf8')
    calendar.tick(root, config, at)
    assert json.loads(config.read_text())['transition_only'] is False
