"""SQLite campaign boundary, integrity and checkpoint recovery."""
import json
import sqlite3
import zlib

import pytest

from lakatos.discovery.campaign_store import Store


def _policy(cap=1 << 20):
    return dict(plan=[dict(id='first', seed=3), dict(id='next', seed=7)], stored_bytes=cap)


def test_open_never_creates_or_overwrites(tmp_path):
    path = tmp_path / 'a #1.sqlite'
    with pytest.raises(FileNotFoundError):
        Store.open(path)
    assert not path.exists()
    policy = _policy()
    with Store.create(path, policy) as store:
        assert store.path == path.resolve()
        store.policy['plan'].clear()
        policy['plan'].clear()
        assert store.policy == _policy()
        with pytest.raises(ValueError, match='unfinished'):
            store.read('next')
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        Store.create(path, _policy())
    with Store.open(path) as store:
        assert store.count == 0
    assert before == path.read_bytes()


def test_semantic_digest_excludes_resources_and_survives_resume(tmp_path):
    jobs = _policy()['plan']
    a, b = tmp_path / 'one.db', tmp_path / 'two.db'
    evidence = dict(steps=[dict(status='refuted', witness=[1, 3])], scope='sampled')
    with Store.create(a, _policy()) as store:
        initial = store.digest
        store.append(jobs[0], evidence, {'ms': 4})
        partial = store.digest
        store.append(jobs[1], {'observed': 'α'}, {'ms': 2})
        completed = store.digest
        assert len({initial, partial, completed}) == 3
    with Store.create(b, _policy()) as store:
        assert store.digest == initial
        store.append(jobs[0], dict(reversed(list(evidence.items()))), {'ms': 101})
    with Store.open(b) as store:
        assert (store.count, store.digest) == (1, partial)
        assert store.resources('first') == {'ms': 101}
        assert store.read('first') == evidence
        store.append(jobs[1], {'observed': 'α'}, {})
        assert (store.count, store.digest) == (2, completed)
        with pytest.raises(ValueError, match='duplicate'):
            store.append(jobs[1], {}, {})


def test_frozen_order_and_unique_ids(tmp_path):
    path = tmp_path / 'test.db'
    jobs = _policy()['plan']
    bad = dict(_policy(), plan=[jobs[0], jobs[0]])
    with pytest.raises(ValueError, match='duplicate'):
        Store.create(path, bad)
    assert not path.exists()
    with Store.create(path, _policy()) as store:
        for job in (jobs[1], dict(jobs[0], seed=4), dict(jobs[0], seed=3.0)):
            with pytest.raises(ValueError, match='out-of-order'):
                store.append(job, {}, {})
        with pytest.raises(ValueError):
            store.append(jobs[0], {'accuracy': float('nan')}, {})
        with pytest.raises(ValueError, match='noncanonical'):
            store.append(jobs[0], {'ranks': {2: 1, 12: 2}}, {})
        assert store.count == 0
        store.append(jobs[0], {}, {})
        with pytest.raises(ValueError, match='duplicate'):
            store.append(jobs[0], {}, {})


def test_partial_write_rolls_back_and_stale_handle_cannot_write(tmp_path):
    path = tmp_path / 'test.db'
    jobs = _policy()['plan']
    with Store.create(path, _policy()) as store, Store.open(path) as stale:
        # Abort the second SQL statement after the checkpoint insert succeeds.
        store._db.execute('''CREATE TEMP TRIGGER fail_before_commit
                             BEFORE UPDATE ON campaign
                             BEGIN SELECT RAISE(ABORT, 'interrupt'); END''')
        with pytest.raises(ValueError, match='interrupt'):
            store.append(jobs[0], {}, {})
        assert store.count == 0
        with Store.open(path) as reopened:
            assert reopened.count == 0
            with pytest.raises(ValueError, match='unfinished'):
                reopened.read('first')
        store._db.execute('DROP TRIGGER fail_before_commit')
        store.append(jobs[0], {}, {})
        with pytest.raises(ValueError, match='stale'):
            stale.append(jobs[0], {}, {})
        with pytest.raises(ValueError, match='stale'):
            stale.read('first')


@pytest.mark.parametrize('sql,args', [
    ('PRAGMA user_version=99', ()),
    ('CREATE TABLE unexpected (id INTEGER)', ()),
    ('DELETE FROM campaign', ()),
    ('DELETE FROM checkpoint', ()),
    ('UPDATE checkpoint SET step=3', ()),
    ('UPDATE checkpoint SET job_id=?', ('new',)),
    ('UPDATE checkpoint SET digest=?', ('broken',)),
    ('UPDATE checkpoint SET payload=?', (b'bad',)),
    ('UPDATE checkpoint SET payload=?', (zlib.compress(b'{}'),)),
    ('UPDATE checkpoint SET payload=?', (zlib.compress(b'{}')[:-1],)),
    ('UPDATE checkpoint SET resources=?', (b'{"ms":6}',)),
    ('UPDATE checkpoint SET resources=?', ('{}',)),
    ('UPDATE campaign SET policy=?', (json.dumps(_policy(2 << 20), sort_keys=True,
                                                   separators=(',', ':')).encode(),)),
    ('UPDATE campaign SET completed=0', ()),
])
def test_corruption_is_rejected_without_repair(tmp_path, sql, args):
    path = tmp_path / 'corrupt.db'
    with Store.create(path, _policy()) as store:
        store.append(store.policy['plan'][0], {'accepted': False}, {'ms': 1})
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute(sql, args)
    finally:
        db.close()
    before = path.read_bytes()
    with pytest.raises(ValueError):
        Store.open(path)
    assert before == path.read_bytes()


def test_invalid_file_and_storage_limits(tmp_path):
    broken = tmp_path / 'broken.db'
    broken.write_bytes(b'incomplete database')
    with pytest.raises(ValueError):
        Store.open(broken)
    assert broken.read_bytes() == b'incomplete database'
    path = tmp_path / 'small.db'
    cap = 64 << 10
    with Store.create(path, _policy(cap)) as store:
        job = store.policy['plan'][0]
        # Resources are retained uncompressed and cannot bypass the file cap.
        with pytest.raises(ValueError):
            store.append(job, {}, {'fixture': 'x' * cap})
        assert store.count == 0
    assert path.stat().st_size <= cap
    with Store.open(path) as store:
        store.append(job, {}, {})
        assert store.count == 1
