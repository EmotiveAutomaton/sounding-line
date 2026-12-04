"""Durable final-produce watcher. It queues work to ONE existing Codex thread.

No research execution, model calls, stage creation, or scientific interpretation.
Queue acceptance and completed write-through are separate states. A failed or
ambiguous send remains visible; a cancel file is checked just before every send.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import errno
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from codex_common import REPO, STATE, atomic_json, audit, database, digest, get, put, singleton
import codex_queue_api
from grind_coverage import actionable

sys.path.insert(0, str(REPO))
from runners.stage9.process_identity import native_identity


DEADLINE_PATH = "[watch deadline: inspect queue liveness]"
HEALTH_PATH = "[queue health: inspect progress, failures, locks and authorized next work]"
DEFAULT_ROUTINE_SECONDS = 1800


def owner_active(db, now):
    # A stale active hook must not suppress recovery indefinitely after a crash.
    return (get(db, "owner_phase") == "active"
            and now - get(db, "owner_seen", 0) < 900)


def urgent(event, config):
    name = Path(event["path"]).name.upper()
    if config.get("block_mode"):
        return name in {"INTERRUPT.JSON", "INTERRUPTS.JSON"} or event["path"] in config.get("urgent_paths", ())
    prompt_events = config.get("transition_only") or config.get("owner_idle_requires_work")
    return ((prompt_events and event["path"] not in {DEADLINE_PATH, HEALTH_PATH})
            or name in {"FAILED.JSON", "PAUSED.JSON", "INTERRUPT.JSON", "INTERRUPTS.JSON"}
            or name.endswith("_FAILED.JSON")
            or event["path"] in config.get("urgent_paths", []))


def schedule(after_seconds, reason, *, expected_seconds=None, state=STATE, now=None):
    """Persist one owner-scoped early check-in; this grants no execution authority."""
    now = time.time() if now is None else now
    if not math.isfinite(after_seconds) or not 60 <= after_seconds <= 28800:
        raise ValueError("Next wake must be between 60 seconds and eight hours away")
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        raise ValueError("A brief reason for the next wake is required")
    if expected_seconds is not None and (not math.isfinite(expected_seconds)
                                        or expected_seconds < after_seconds):
        raise ValueError("Expected finish must be at or after the early wake")
    with database(state) as db:
        db.execute("BEGIN IMMEDIATE")
        owner = get(db, "owner")
        if not owner:
            raise ValueError("Bind an owner before scheduling a wake")
        previous = get(db, "wake_plan")
        if previous and previous.get("event_id"):
            row = db.execute("SELECT acknowledged FROM events WHERE id=?",
                             (previous["event_id"],)).fetchone()
            if row and row["acknowledged"] is None:
                raise ValueError("Inspect and acknowledge the previous deadline before replacing it")
        plan = {"id": uuid.uuid4().hex, "owner": owner, "created": now,
                "due": now + after_seconds, "reason": reason.strip(),
                "expected_finish": None if expected_seconds is None else now + expected_seconds}
        put(db, "wake_plan", plan)
        audit(db, "wake_schedule", {"previous": previous, "plan": plan})
    return plan


def health_check(config, db, now):
    """Opt-in recurring inspection; activity and unrelated ACKs cannot defer it."""
    interval = config.get("health_interval_seconds")
    if interval is None:
        return []
    if (isinstance(interval, bool) or not isinstance(interval, (int, float))
            or not math.isfinite(interval) or not 60 <= interval <= 28800):
        raise ValueError("Health interval must be between 60 seconds and eight hours")
    owner = get(db, "owner")
    if not owner:
        return []
    plan = get(db, "health_schedule")
    if not plan or plan["owner"] != owner:
        plan = {"id": uuid.uuid4().hex, "owner": owner, "interval_seconds": interval,
                "enabled_at": now, "last_inspected": None, "due": now + interval}
        put(db, "health_schedule", plan)
    if plan["interval_seconds"] != interval:
        raise ValueError("Reconcile existing health schedule before changing its interval")
    if now < plan["due"] or plan.get("event_id"):
        return []
    event = add_event(db, HEALTH_PATH, "health:" + plan["id"], now)
    put(db, "health_schedule", plan | {"event_id": event})
    return [event]


def candidates(config, repo=REPO):
    paths = {repo / p for p in config.get("paths", [])}
    inventory_path = repo / ".agent-state/queue-produces.json"
    if config.get("queue_inventory"):
        inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
        if digest(repo / "runners/run_queue.py") != inventory["source_sha256"]:
            raise ValueError("Queue source changed; run codex_watch.py register-queue after review")
        paths.update(repo / name for name in inventory["paths"])
    for name in config.get("manifests", []):
        manifest = repo / name
        if not manifest.exists():
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for row in data.values():
            if isinstance(row, dict) and row.get("produces"):
                p = Path(row["produces"])
                paths.add(p if p.is_absolute() else repo / p)
    for path in paths:
        path = path.resolve()
        if not path.is_relative_to(repo.resolve()):
            raise ValueError(f"Watch path outside this repository: {path}")
        yield path


def add_event(db, path, content_hash, now):
    event_id = hashlib.sha256((path + "\0" + content_hash).encode()).hexdigest()[:24]
    db.execute("INSERT OR IGNORE INTO events (id,path,digest,created) VALUES (?,?,?,?)",
               (event_id, path, content_hash, now))
    return event_id


def process_transitions(config, db, repo, now):
    """Cheap native supervision. Healthy processes never create agent events."""
    changes = []
    for job in config.get("process_watches", []):
        output = (repo / job["failure_output"]).resolve()
        terminals = [(repo / p).resolve() for p in job["terminal_paths"]]
        if not output.is_relative_to(repo.resolve()) or any(not p.is_relative_to(repo.resolve()) for p in terminals):
            raise ValueError("Process watch path outside repository")
        if output.exists():
            continue
        # A final produce owns the completion/failure notification, even during
        # the short interval before its native worker actually exits.
        if any(p.is_file() and valid_json(p) for p in terminals):
            continue
        try:
            actual = native_identity(job["native"]["pid"])
            if actual == job["native"]:
                continue
            reason = "process disappeared without terminal output" if actual is None else "PID identity changed without terminal output"
        except OSError as exc:
            actual = None
            reason = "native supervision unavailable: " + type(exc).__name__
        record = {"at": now, "status": "MONITOR_FAILED", "reason": reason,
                  "expected_native": job["native"], "observed_native": actual,
                  "terminal_paths": job["terminal_paths"], "scientific_verdict": False}
        atomic_json(output, record)
        changes.append(add_event(db, output.relative_to(repo.resolve()).as_posix(), digest(output), now))
    return changes


def valid_json(path):
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            return False
        # Producers use both uppercase and lowercase terminal states. This is
        # notification ownership only, never scientific admission or acceptance.
        status = record.get("status")
        # A saved cooperative pause ends this worker without completing science.
        # Accept only the runtime's explicit pause receipt, not a progress label.
        saved_pause = (path.name == "PAUSED.json" and status == "PAUSED"
                       and record.get("scientific_admission") is False
                       and isinstance(record.get("resume"), str) and bool(record["resume"])
                       and isinstance(record.get("card"), str) and bool(record["card"])
                       and isinstance(record.get("saved_result_sha256"), str)
                       and re.fullmatch(r"[0-9a-f]{64}", record["saved_result_sha256"]) is not None)
        # Week 3 pauses carry a mandatory owner validation flag rather than a
        # completed-result digest. Recognize the exact bounded runtime schema;
        # this ends supervision only and never admits the saved checkpoints.
        reason = record.get("reason")
        cpu = record.get("cpu_seconds")
        checkpoint_pause = (path.name == "PAUSED.json" and status == "PAUSED"
                            and record.get("scientific_admission") is False
                            and record.get("checkpoint_validation_required") is True
                            and isinstance(record.get("card"), str) and bool(record["card"])
                            and isinstance(record.get("at"), str) and bool(record["at"])
                            and type(cpu) in (int, float) and math.isfinite(cpu) and cpu >= 0
                            and isinstance(reason, dict)
                            and isinstance(reason.get("at"), str) and bool(reason["at"])
                            and reason.get("reason") in {
                                "resource_floor", "week_drain", "week5_drain", "owner_cancel",
                                "cpu_projection_above_cumulative_S4_cap"})
        # Week 5's bounded producer quantum also ends its native worker.
        # This recognizes a checkpoint receipt, never a completed science result.
        producer = reason.get("producer") if isinstance(reason, dict) else None
        # Producers may return counters rather than a reason string. The
        # runtime's sealed-checkpoint envelope owns their terminal notification;
        # actual checkpoint validation remains mandatory before any resume.
        checkpoints = record.get("checkpoint_outputs")
        counter_valid = (isinstance(producer, dict) and
                         ("phase" not in producer or
                          (isinstance(producer["phase"], str) and bool(producer["phase"]))) and
                         (not ({"completed", "total"} & producer.keys()) or
                          (type(producer.get("completed")) is int
                           and type(producer.get("total")) is int
                           and 0 <= producer["completed"] < producer["total"])))
        counter_pause = (counter_valid
                         and record.get("paused_operation") in {"execute", "verify"}
                         and isinstance(checkpoints, dict) and bool(checkpoints)
                         and all(isinstance(k, str) and bool(k)
                                 and isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)
                                 for k, v in checkpoints.items()))
        producer_pause = (path.name == "PAUSED.json" and status == "PAUSED"
                          and record.get("scientific_admission") is False
                          and record.get("checkpoint_validation_required") is True
                          and isinstance(record.get("card"), str) and bool(record["card"])
                          and isinstance(record.get("at"), str) and bool(record["at"])
                          and type(cpu) in (int, float) and math.isfinite(cpu) and cpu >= 0
                          and isinstance(reason, dict)
                          and reason.get("reason") == "Producer checkpoint quantum"
                          and isinstance(producer, dict) and producer.get("status") == "yielded"
                          and ((isinstance(producer.get("reason"), str) and bool(producer["reason"]))
                               or counter_pause))
        # The AT precision worker's self-owned native memory guard writes an
        # exact request envelope, without the supervisor's timestamp/reason.
        # This owns notification only; sealed bytes still need resume validation.
        guard_identity = reason.get("identity") if isinstance(reason, dict) else None
        guard_snapshot = reason.get("snapshot") if isinstance(reason, dict) else None
        native_guard_identity = (isinstance(guard_identity, dict)
            and type(guard_identity.get("pid")) is int and guard_identity["pid"] > 0
            and type(guard_identity.get("creation_time")) in (int, float)
            and math.isfinite(guard_identity["creation_time"]) and guard_identity["creation_time"] > 0
            and isinstance(guard_identity.get("executable"), str) and bool(guard_identity["executable"])
            and isinstance(guard_identity.get("command_line"), list) and bool(guard_identity["command_line"])
            and all(isinstance(arg, str) for arg in guard_identity["command_line"])
            and bool(guard_identity["command_line"][0]))
        native_guard_snapshot = (isinstance(guard_snapshot, dict)
            and ((set(guard_snapshot) == {"commit_headroom_bytes", "ram_available_bytes"}
                  and all(type(v) is int and v >= 0 for v in guard_snapshot.values()))
                 or (set(guard_snapshot) == {"memory_query_error"}
                     and isinstance(guard_snapshot["memory_query_error"], str)
                     and bool(guard_snapshot["memory_query_error"])
                     and reason.get("reason") == "native precision memory guard requested a sealed-block yield")))
        native_guard_pause = (path.name == "PAUSED.json" and status == "PAUSED"
            and record.get("scientific_admission") is False
            and record.get("checkpoint_validation_required") is True
            and isinstance(record.get("card"), str) and bool(record["card"])
            and isinstance(record.get("at"), str) and bool(record["at"])
            and type(cpu) in (int, float) and math.isfinite(cpu) and cpu >= 0
            and isinstance(reason, dict) and reason.get("reason") in {
                "precision verification resource admission refused",
                "native precision memory guard requested a sealed-block yield"}
            and native_guard_identity and native_guard_snapshot
            and record.get("paused_operation") in {"execute", "verify"}
            and isinstance(checkpoints, dict) and bool(checkpoints)
            and all(isinstance(k, str) and bool(k) and isinstance(v, str)
                    and re.fullmatch(r"[0-9a-f]{64}", v) for k, v in checkpoints.items()))
        # Finite coordinators retain PID-suffixed, statusless exception receipts.
        # Recognize that exact filename/field shape without accepting a running
        # record, arbitrary error log or malformed exception as a terminal.
        pid_failure = (re.fullmatch(r"FAILED-[1-9][0-9]*\.json", path.name) is not None
                       and "status" not in record
                       and all(isinstance(record.get(key), str) and bool(record[key])
                               for key in ("at", "error", "traceback")))
        return ((isinstance(status, str) and status.upper() in {"COMPLETE", "PASS", "FITTED", "FAILED"})
                or (path.name == "FAILED.json" and "error" in record) or pid_failure
                or saved_pause or checkpoint_pause or producer_pause or native_guard_pause)
    except (ValueError, OSError):
        return False


def scan(config, *, repo=REPO, state=STATE, baseline=False, now=None, baseline_since=None):
    now = time.time() if now is None else now
    files = list(candidates(config, repo))
    changes = []
    with database(state) as db:
        db.execute("BEGIN IMMEDIATE")
        for path in files:
            name = path.relative_to(repo.resolve()).as_posix()
            stat = path.stat() if path.exists() else None
            stamp = (stat.st_size, stat.st_mtime_ns) if stat else (None, None)
            prior_stat = db.execute("SELECT size,mtime_ns FROM file_stats WHERE path=?", (name,)).fetchone()
            if not baseline and prior_stat and tuple(prior_stat) == stamp:
                continue
            current = digest(path)
            # A migration may span a running experiment. New landings during the
            # cutover must not be marked as already processed by initial baselining.
            if baseline and baseline_since is not None and current and path.stat().st_mtime > baseline_since:
                db.execute("INSERT OR REPLACE INTO observed VALUES (?,NULL)", (name,))
                continue
            old = db.execute("SELECT digest FROM observed WHERE path=?", (name,)).fetchone()
            if current and not baseline and (old is None or current != old[0]):
                # Refuse partially written JSON; try it next poll without moving the baseline.
                if path.suffix == ".json":
                    try:
                        json.loads(path.read_text(encoding="utf-8"))
                    except (ValueError, OSError):
                        continue
                changes.append(add_event(db, name, current, now))
            # Absence is retained: removing and recreating the same bytes needs inspection.
            db.execute("INSERT OR REPLACE INTO observed VALUES (?,?)", (name, current))
            db.execute("INSERT OR REPLACE INTO file_stats VALUES (?,?,?)", (name, *stamp))
        idle_seconds = config.get("owner_idle_seconds", config.get("fallback_seconds", 21600))
        put(db, "watch_idle_seconds", idle_seconds)
        if baseline:
            put(db, "baseline_at", now)
            put(db, "last_fallback", now)
        elif not config.get("transition_only"):
            plan = get(db, "wake_plan")
            planned = plan and plan["owner"] == get(db, "owner")
            if planned and now >= plan["due"]:
                if not plan.get("event_id") and not owner_active(db, now):
                    event = add_event(db, DEADLINE_PATH, "planned:" + plan["id"], now)
                    changes.append(event)
                    put(db, "wake_plan", plan | {"event_id": event})
            elif (not planned or config.get("owner_idle_requires_work")) and not owner_active(db, now):
                attended = max(get(db, "last_fallback", now), get(db, "owner_seen", 0),
                               get(db, "last_acknowledged", 0))
                if now - attended >= idle_seconds and (
                    not config.get("owner_idle_requires_work") or actionable(
                        state, get(db, "owner"), now=datetime.fromtimestamp(now, timezone.utc),
                        include_in_progress=True)
                ):
                    pending = db.execute(
                        "SELECT 1 FROM events WHERE path=? AND acknowledged IS NULL LIMIT 1",
                        (DEADLINE_PATH,)).fetchone()
                    if not pending:
                        changes.append(add_event(db, DEADLINE_PATH, str(int(now)), now))
                    put(db, "last_fallback", now)
        if not baseline:
            changes.extend(process_transitions(config, db, repo, now))
            changes.extend(health_check(config, db, now))
        put(db, "last_scan", now)
    return changes


def prompt(events):
    rows = "\n".join(f"- {e['id']}: {e['path']}" for e in events)
    return ("Sounding Line operational wake. Continue the existing authorized task and load "
        ".agents/skills/grind/SKILL.md. Inspect these final produces or liveness events; "
        "this message contains no scientific verdict and grants no new research, gear, "
        "spend, or delegation authority. Follow the active stage's internal write-through "
        "and final-packet policy. Do not report unfinished per-artifact scores.\n" + rows +
        "\nAfter each full write-through (or documented liveness inspection), acknowledge "
        "with python tools/codex_watch.py ack EVENT_ID. Do not acknowledge merely receiving this message. "
        "For a queue-health event, inspect actual native identities, progress and output freshness, "
        "failures, locks, resource limits, runnable authorized work and watcher delivery health. "
        "Document the inspection and perform authorized recovery before ACK; an intentional "
        "gear pause is not a failed queue and grants no permission to restart parked GPU work.")


def deliver(config, *, state=STATE, repo=REPO, runner=subprocess.run, now=None, native_sender=None):
    # ACKs can arrive inside a send. Serialize the whole transport operation,
    # rather than relying on the event state remaining 'sending' until return.
    lock=singleton(state/'wake-delivery.lock')
    try:
        lock.__enter__()
    except OSError as exc:
        if exc.errno in {errno.EACCES,errno.EAGAIN}:
            return 'delivery-in-progress'
        raise
    try:
        return _deliver(config,state=state,repo=repo,runner=runner,now=now,
                        native_sender=native_sender)
    finally:
        lock.__exit__(None,None,None)


def consumed_block_delivery(db, config, owner, now):
    """Allow a later block boundary after the native owner consumed the prior wake."""
    if not (config.get("block_mode") and config.get("single_pending_wake")
            and config.get("queue_transport") == "native-api"):
        return False
    check = get(db, "native_queue_reconciliation") or {}
    if (check.get("present") != [] or check.get("unrecognized_wakes") != []
            or not 0 <= now - check.get("at", 0) <= max(1, config.get("interval_seconds", 60)) * 2):
        return False
    # A hook receipt in another session, a missing transport ID, and an
    # uncertain or in-flight send each keep the one-pending guard closed.
    uncertain = db.execute(
        "SELECT 1 FROM events e LEFT JOIN deliveries d ON d.event_id=e.id "
        "WHERE e.acknowledged IS NULL AND e.state IN ('queued','sending','unknown') "
        "AND (e.state != 'queued' OR e.queue_id IS NULL OR d.session IS NULL "
        "OR d.session != ? OR d.at > ?) LIMIT 1", (owner, check["at"])).fetchone()
    return uncertain is None


def _deliver(config, *, state=STATE, repo=REPO, runner=subprocess.run, now=None, native_sender=None):
    now = time.time() if now is None else now
    if (state / "watch.cancel").exists():
        return "cancelled"
    with database(state) as db:
        db.execute("BEGIN IMMEDIATE")
        owner = get(db, "owner")
        if not owner:
            return "no-owner"
        assigned = db.execute("SELECT 1 FROM events WHERE state IN ('queued','sending','unknown') "
                              "AND acknowledged IS NULL LIMIT 1").fetchone()
        if assigned and not consumed_block_delivery(db, config, owner, now):
            return "awaiting-acknowledgement"
        events = [dict(r) for r in db.execute(
            "SELECT * FROM events WHERE state='pending' AND acknowledged IS NULL "
            "AND next_try<=? ORDER BY created", (now,))]
        if assigned:
            # A consumed message is still a scientific obligation. Only a fresh
            # block boundary can generate another message while those reports wait.
            plan = get(db, "wake_plan") or {}
            events = [e for e in events if urgent(e, config) or (
                e["path"] == DEADLINE_PATH and plan.get("owner") == owner
                and plan.get("event_id") == e["id"] and now >= plan["due"])]
            if not events:
                return "awaiting-acknowledgement"
        if not events:
            return "nothing-pending"
        # A running owner will see durable events in its handoff. Urgency cannot
        # manufacture another queued turn while that owner is already working.
        if config.get('single_pending_wake') and owner_active(db, now):
            return "owner-active"
        # Inspect urgency before limiting the batch: a failure must not sit behind
        # twenty routine successes. Keep the original outbox/acknowledgment guard.
        events.sort(key=lambda event: (not urgent(event, config), event["created"]))
        if not urgent(events[0], config):
            if owner_active(db, now):
                return "owner-active"
            plan = get(db, "wake_plan")
            if any(e["path"] == HEALTH_PATH or (
                    config.get("owner_idle_requires_work") and e["path"] == DEADLINE_PATH
            ) for e in events):
                pass  # A due health inspection cannot wait for unrelated coalescing or an ETA.
            elif plan and plan["owner"] == owner:
                if now < plan["due"]:
                    return "scheduled"
            else:
                attended = max(get(db, "owner_seen", 0), get(db, "last_acknowledged", 0),
                               get(db, "last_dispatch", 0))
                if attended and now < attended + config.get("routine_interval_seconds", DEFAULT_ROUTINE_SECONDS):
                    return "coalescing"
        events = events[:20]
        claimed = []
        for event in events:
            updated = db.execute("UPDATE events SET state='sending',attempts=attempts+1 "
                                 "WHERE id=? AND acknowledged IS NULL", (event["id"],))
            if updated.rowcount:
                claimed.append(event)
        events = claimed
        if not events:
            return "nothing-pending"
    if (state / "watch.cancel").exists():
        with database(state) as db:
            for event in events:
                db.execute("UPDATE events SET state='pending' WHERE id=? AND acknowledged IS NULL",
                           (event["id"],))
        return "cancelled"
    cmd = [config["codex"], "queue", "--thread", owner, "--message", prompt(events)]
    if config.get("remote"):
        cmd += ["--remote", config["remote"]]
    try:
        if config.get('queue_transport') == 'native-api':
            if config.get('remote'):
                raise ValueError('native local queue cannot substitute for configured remote')
            sender = native_sender or codex_queue_api.deliver
            queue_id = sender(config['codex'], repo, state, owner, prompt(events), [e['id'] for e in events])
            status, error = 'queued', None
        else:
            status, queue_id, error = deliver_cli(cmd, runner, repo, owner)
    except codex_queue_api.QueueBusy:
        with database(state) as db:
            for event in events:
                db.execute("UPDATE events SET state='pending',attempts=attempts-1 "
                           "WHERE id=? AND acknowledged IS NULL", (event['id'],))
        return 'native-queue-pending'
    except (TimeoutError, RuntimeError, ValueError, OSError, KeyError, TypeError) as exc:
        # Native writes can be accepted before an exception; require reconciliation.
        status, queue_id, error = 'unknown', None, type(exc).__name__ + '; inspect native queue before retry'
    with database(state) as db:
        if status == "queued":
            put(db, "last_dispatch", now)
        for event in events:
            attempts = event["attempts"] + 1
            settled = "failed" if status == "pending" and attempts >= 5 else status
            # Delivery can finish after the owner has already landed and ACKed.
            # Retain the transport evidence without reopening processed work.
            db.execute("UPDATE events SET state=CASE WHEN acknowledged IS NULL THEN ? "
                       "ELSE 'acknowledged' END,queue_id=?,error=?,"
                       "next_try=CASE WHEN acknowledged IS NULL THEN ? ELSE next_try END WHERE id=?",
                (settled, queue_id, error, now + min(3600, 60 * 2**attempts), event["id"]))
    return status


def reconcile_native_queue(config, *, state=STATE, repo=REPO, now=None, reconciler=None):
    """Keep transport backlog separate from scientific landing acknowledgments."""
    if not config.get('single_pending_wake') or config.get('queue_transport')!='native-api':
        return None
    now=time.time() if now is None else now
    with database(state) as db:
        owner=get(db,'owner')
        if not owner: return None
        known={r['id']:dict(r) for r in db.execute('SELECT * FROM events')}
    inspect=reconciler or codex_queue_api.reconcile_owner
    result=inspect(config['codex'],repo,state,owner,known,prompt)
    present={e:item['queue_id'] for item in result['present'] for e in item['event_ids']}
    with database(state) as db:
        db.execute('BEGIN IMMEDIATE')
        if get(db,'owner')!=owner: raise ValueError('owner changed during queue inspection')
        missing=get(db,'native_queue_missing',{})
        next_missing={}
        for eid,qid in present.items():
            db.execute("UPDATE events SET state='queued',queue_id=?,error=NULL "
                       "WHERE id=? AND acknowledged IS NULL",(qid,eid))
        rows=db.execute("SELECT events.*,deliveries.at AS delivered_at FROM events "
            "LEFT JOIN deliveries ON events.id=deliveries.event_id "
            "WHERE acknowledged IS NULL AND state='queued'").fetchall()
        for row in rows:
            if row['id'] in present or row['delivered_at'] is not None: continue
            # Missing means consumed OR deleted. Allow hooks to record consumption
            # and the active owner to finish; require two separated observations.
            first=missing.get(row['id'],now)
            if now-first>=60 and not owner_active(db,now):
                db.execute("UPDATE events SET state='pending',queue_id=NULL,next_try=0,"
                           "error=NULL WHERE id=? AND acknowledged IS NULL",(row['id'],))
                audit(db,'wake_queue_missing_recovered',{'event_id':row['id'],
                    'previous_queue_id':row['queue_id'],'absent_since':first})
            else: next_missing[row['id']]=first
        put(db,'native_queue_missing',next_missing)
        put(db,'native_queue_reconciliation',{'at':now,**result})
        for item in result['retired']: audit(db,'acknowledged_wake_retired',item)
    return result


def deliver_cli(cmd, runner, repo, owner):
    try:
        result = runner(cmd, cwd=repo, capture_output=True, text=True, timeout=45,
                        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        match = re.search(r"Queued message ([0-9a-f-]+) for thread ([0-9a-f-]+)", result.stdout)
        if result.returncode == 0 and match and match[2] == owner:
            status, queue_id, error = "queued", match[1], None
        else:
            # A zero exit without the documented receipt is ambiguous, not successful.
            status, queue_id = ("unknown" if result.returncode == 0 else "pending"), None
            error = f"queue exit={result.returncode}; valid receipt absent"
    except subprocess.TimeoutExpired:
        status, queue_id, error = "unknown", None, "queue timed out; inspect queue before retry"
    except OSError as exc:
        status, queue_id, error = "pending", None, type(exc).__name__
    return status, queue_id, error


def acknowledge(event_id, *, state=STATE, now=None):
    now = time.time() if now is None else now
    with database(state) as db:
        row = db.execute("SELECT state,acknowledged FROM events WHERE id=?", (event_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown event ID")
        if row["acknowledged"] is not None:
            return  # Repeated ACKs cannot move the recurring inspection clock.
        db.execute("UPDATE events SET state='acknowledged',acknowledged=? WHERE id=?",
                   (now, event_id))
        put(db, "last_acknowledged", now)
        health = get(db, "health_schedule")
        if health and health["owner"] == get(db, "owner") and health.get("event_id") == event_id:
            put(db, "health_schedule", {"id": uuid.uuid4().hex, "owner": health["owner"],
                "interval_seconds": health["interval_seconds"], "last_inspected": now,
                "due": now + health["interval_seconds"]})
        plan = get(db, "wake_plan")
        if plan and plan.get("event_id") == event_id:
            put(db, "wake_plan", None)
            put(db, "last_fallback", now)


def register_queue(*, repo=REPO, state=STATE):
    """Explicit, agent-reviewed inventory step; the waiting service never imports code.

    run_name avoids the queue's __main__ entry point. This reads the same constructed
    STAGES the engine sees, including loops and composed paths missed by text scans.
    """
    import runpy
    source = repo / "runners/run_queue.py"
    module = runpy.run_path(str(source), run_name="codex_queue_inventory")
    paths = []
    for stage in module["STAGES"]:
        produce = stage.get("produces")
        if produce:
            paths.append(produce)
        elif stage["name"] == "multiplicity":
            # Existing always-run audit intentionally bypasses a skip guard.
            paths.append("results/multiplicity.json")
        else:
            raise ValueError(f"Stage without a final produce: {stage['name']}")
    atomic_json(state / "queue-produces.json", {"source_sha256": digest(source), "paths": sorted(set(paths))})
    return len(paths)


def status(state=STATE):
    with database(state) as db:
        return {"owner": get(db, "owner"), "owner_phase": get(db, "owner_phase"),
            "owner_seen": get(db, "owner_seen"), "wake_plan": get(db, "wake_plan"),
            "last_dispatch": get(db, "last_dispatch"), "last_acknowledged": get(db, "last_acknowledged"),
            "health_schedule": get(db, "health_schedule"),
            "delivery_decision": get(db, "watch_delivery_decision"),
            "native_queue_reconciliation": get(db, "native_queue_reconciliation"),
            "watcher": get(db, "watcher"), "last_scan": get(db, "last_scan"),
            "watch_error": get(db, "watch_error"),
            "cancelled": (state / "watch.cancel").exists(),
            "wake_probe_received": get(db, "wake_probe_received"),
            "events": [dict(r) for r in db.execute("SELECT events.*,deliveries.at AS delivered_at "
                "FROM events LEFT JOIN deliveries ON events.id=deliveries.event_id "
                "WHERE acknowledged IS NULL")],
            "notification_failures": [dict(r) for r in db.execute(
                "SELECT * FROM notifications WHERE state NOT IN ('sent')")],
            "recent_hooks": [dict(r) for r in db.execute("SELECT * FROM audit ORDER BY at DESC LIMIT 8")]}


def run(config, state=STATE, repo=REPO):
    with singleton(state / "watcher.lock"):
        with database(state) as db:
            # A crash between queue acceptance and persisting its ID cannot safely replay.
            db.execute("UPDATE events SET state='unknown',error='watcher restarted during send; reconcile queue' "
                       "WHERE state='sending' AND acknowledged IS NULL")
            put(db, "watcher", {"pid": os.getpid(), "started": time.time(),
                "source_sha256": digest(Path(__file__)),
                "queue_api_sha256": digest(Path(codex_queue_api.__file__)),
                "common_sha256": digest(Path(__file__).with_name("codex_common.py"))})
        while not (state / "watch.cancel").exists():
            try:
                if (state / "watch.json").exists():
                    config = json.loads((state / "watch.json").read_text(encoding="utf-8"))
                scan(config, repo=repo, state=state)
                reconcile_native_queue(config, repo=repo, state=state)
                decision = deliver(config, repo=repo, state=state)
                with database(state) as db:
                    put(db, "watch_error", None)
                    put(db, "watch_delivery_decision", {"at": time.time(), "decision": decision})
            except Exception as exc:
                with database(state) as db:
                    put(db, "watch_error", type(exc).__name__ + ": " + str(exc)[:200])
            # The helper waits, not an occupied agent turn. Cancellation latency <= 1 second.
            for _ in range(max(1, int(config.get("interval_seconds", 60)))):
                if (state / "watch.cancel").exists():
                    break
                time.sleep(1)


def wait_stopped(state=STATE, timeout=50):
    """Wait for the cancelled helper to release its kernel lock before resuming."""
    deadline = time.monotonic() + timeout
    while True:
        try:
            with singleton(state / "watcher.lock"):
                return
        except OSError:
            if time.monotonic() >= deadline:
                raise TimeoutError("Watcher still holds its lock; cancellation remains in place")
            time.sleep(0.2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["baseline", "scan", "run", "deliver", "status", "bind", "handoff", "register", "register-queue", "ack", "retry", "cancel", "wait-stopped", "schedule"])
    parser.add_argument("value", nargs="?")
    parser.add_argument("--previous", help="Current owner UUID for an explicit cancelled-watcher handoff")
    parser.add_argument("--since", type=float, help="Baseline cutoff epoch; newer produces remain pending")
    parser.add_argument("--reason", help="Why the next conservative check-in is useful")
    parser.add_argument("--expected-seconds", type=float, help="Estimated time until the next needed intervention")
    args = parser.parse_args()
    if args.command == "schedule":
        print(json.dumps(schedule(float(args.value), args.reason, expected_seconds=args.expected_seconds), indent=2))
        return
    if args.command == "wait-stopped":
        wait_stopped(); return
    if args.command == "status":
        print(json.dumps(status(), indent=2)); return
    if args.command == "bind":
        uuid.UUID(args.value)
        with database() as db:
            previous = get(db, "owner")
            if previous and previous != args.value:
                raise ValueError("Another session owns the watcher; use the documented handoff procedure")
            put(db, "owner", args.value)
            put(db, "owner_phase", "active")
        return
    if args.command == "ack":
        acknowledge(args.value); return
    if args.command == "handoff":
        uuid.UUID(args.value)
        if not (STATE / "watch.cancel").exists():
            raise ValueError("Cancel the watcher before handing off ownership")
        with database() as db:
            if get(db, "owner") != args.previous:
                raise ValueError("Previous owner does not match")
            if db.execute("SELECT 1 FROM events WHERE state IN ('queued','sending','unknown') "
                          "AND acknowledged IS NULL").fetchone():
                raise ValueError("Reconcile and acknowledge the old session's outstanding messages first")
            put(db, "owner", args.value)
            put(db, "owner_phase", "active")
        return
    if args.command == "retry":
        with database() as db:
            row = db.execute("SELECT state FROM events WHERE id=?", (args.value,)).fetchone()
            if not row or row[0] not in {"failed", "unknown"}:
                raise ValueError("Retry only a failed/unknown event after reconciling the Codex queue")
            db.execute("UPDATE events SET state='pending',attempts=0,next_try=0,error=NULL WHERE id=?", (args.value,))
        return
    if args.command == "cancel":
        STATE.mkdir(exist_ok=True)
        (STATE / "watch.cancel").write_text("cancel\n"); return
    if args.command == "register-queue":
        print(f"Registered {register_queue()} queue produces")
        return
    config = json.loads((STATE / "watch.json").read_text(encoding="utf-8"))
    if args.command == "register":
        path = (REPO / args.value).resolve()
        name = path.relative_to(REPO).as_posix()
        config["paths"] = sorted(set(config.get("paths", []) + [name]))
        atomic_json(STATE / "watch.json", config)
        print(f"Registered {name}; an already present produce will be inspected, not silently baselined")
        return
    if args.command == "baseline":
        with database() as db:
            if get(db, "baseline_at"):
                raise ValueError("Baseline already exists; do not hide pending landings")
        print(scan(config, baseline=True, baseline_since=args.since))
    elif args.command == "scan":
        print(scan(config))
    elif args.command == "deliver":
        print(deliver(config))
    else:
        run(config)


if __name__ == "__main__":
    main()
