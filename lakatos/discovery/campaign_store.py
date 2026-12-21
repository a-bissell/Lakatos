"""Append-only campaign checkpoints with a replayable semantic digest.

The plan binds each job ID to one ordered decision. One SQLite transaction
persists its evidence and advances the cursor. Host metrics have a separate
checksum so timestamps and memory samples cannot change the replay digest.
These checks detect corruption, they do not authenticate a hostile writer.
"""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import sqlite3
import zlib


VERSION = 1
_MAX = 16 << 20
_SCHEMA = {
    'campaign': '''CREATE TABLE campaign (
        singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
        policy BLOB NOT NULL, fingerprint TEXT NOT NULL,
        completed INTEGER NOT NULL, digest TEXT NOT NULL)''',
    'checkpoint': '''CREATE TABLE checkpoint (
        step INTEGER PRIMARY KEY, job_id TEXT NOT NULL UNIQUE,
        payload BLOB NOT NULL, resources BLOB NOT NULL,
        digest TEXT NOT NULL, checksum TEXT NOT NULL)''',
}


def _dump(obj):
    if type(obj) is not dict:
        raise ValueError('expected a JSON object')
    try:
        data = json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    except (RecursionError, TypeError) as exc:
        raise ValueError('invalid JSON object') from exc
    if len(data) > _MAX:
        raise ValueError('checkpoint object exceeds byte limit')
    return data


def _load(data):
    if type(data) is not bytes or len(data) > _MAX:
        raise ValueError('invalid checkpoint bytes')
    try:
        obj = json.loads(data)
    except RecursionError as exc:
        raise ValueError('invalid checkpoint depth') from exc
    if _dump(obj) != data:
        raise ValueError('noncanonical checkpoint')
    return obj


def _unpack(blob):
    if type(blob) is not bytes:
        raise ValueError('invalid payload')
    stream = zlib.decompressobj()
    try:
        data = stream.decompress(blob, _MAX+1)
    except zlib.error as exc:
        raise ValueError('corrupt payload') from exc
    if len(data) > _MAX or not stream.eof or stream.unused_data:
        raise ValueError('oversized or incomplete payload')
    return data


def _digest(*parts):
    h = hashlib.sha256()
    for part in parts:
        h.update(len(part).to_bytes(8, 'big'))
        h.update(part)
    return h.hexdigest()


def _validate(policy):
    plan = policy.get('plan')
    cap = policy.get('stored_bytes')
    if type(cap) is not int or cap <= 0 or type(plan) is not list or not plan:
        raise ValueError('invalid campaign policy')
    seen = set()
    for job in plan:
        if type(job) is not dict or type(job.get('id')) is not str or not job['id']:
            raise ValueError('invalid job')
        if job['id'] in seen:
            raise ValueError('duplicate job ID')
        seen.add(job['id'])


class Store:
    """Open an existing campaign or create one at a new path. Never overwrite."""

    @classmethod
    def create(cls, path: Path, policy: dict) -> 'Store':
        data = _dump(policy)
        _validate(_load(data))
        Path(path).open('xb').close()
        return cls(path, data)

    @classmethod
    def open(cls, path: Path) -> 'Store':
        if not Path(path).is_file():
            raise FileNotFoundError(path)
        return cls(path)

    def __init__(self, path, initial=None):
        self.path = Path(path).resolve()
        self._db = sqlite3.connect(self.path.as_uri() + '?mode=rw', uri=True,
                                   isolation_level=None)
        try:
            with self._transaction(write=initial is not None):
                db = self._db
                db.execute('PRAGMA trusted_schema=OFF')
                self._version = self._data_version()
                if initial is not None:
                    self._limit(_load(initial)['stored_bytes'])
                    db.execute(f'PRAGMA user_version={VERSION}')
                    for sql in _SCHEMA.values():
                        db.execute(sql)
                    fingerprint = _digest(initial)
                    db.execute('INSERT INTO campaign VALUES (1, ?, ?, 0, ?)',
                               (initial, fingerprint, fingerprint))
                self._verify()
        except BaseException:
            self.close()
            raise

    def _data_version(self):
        return self._db.execute('PRAGMA data_version').fetchone()[0]

    @contextmanager
    def _transaction(self, write=False):
        try:
            with self._db:
                self._db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
                if hasattr(self, '_version') and self._data_version() != self._version:
                    raise ValueError('stale campaign handle, reopen before continuing')
                yield
        except sqlite3.Error as exc:
            raise ValueError(f'campaign database error: {exc}') from exc

    def _limit(self, cap):
        pages = cap // self._db.execute('PRAGMA page_size').fetchone()[0]
        if pages < 1 or self.path.stat().st_size > cap:
            raise ValueError('stored_bytes')
        if self._db.execute(f'PRAGMA max_page_count={pages}').fetchone()[0] > pages:
            raise ValueError('stored_bytes')

    def _verify(self):
        db = self._db
        if db.execute('PRAGMA user_version').fetchone()[0] != VERSION:
            raise ValueError('unsupported campaign version')
        schema = dict(db.execute('SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL'))
        if schema != _SCHEMA or db.execute('PRAGMA integrity_check(1)').fetchone() != ('ok',):
            raise ValueError('invalid campaign schema or database integrity')
        meta = db.execute('SELECT policy, fingerprint, completed, digest FROM campaign '
                          'WHERE length(policy) <= ?', (_MAX,)).fetchone()
        if meta is None:
            raise ValueError('missing campaign policy')
        self._policy, fingerprint, count, head = meta
        policy = _load(self._policy)
        _validate(policy)
        self._limit(policy['stored_bytes'])
        self._plan = policy['plan']
        self._digest, self._count = _digest(self._policy), 0
        if self._digest != fingerprint:
            raise ValueError('campaign policy drift')
        # Check physical lengths before SQLite copies a potentially corrupt
        # BLOB into Python. Allow room for zlib framing on incompressible data.
        oversized = db.execute('SELECT 1 FROM checkpoint WHERE length(payload) > ? '
                               'OR length(resources) > ? LIMIT 1', (_MAX + 65536, _MAX))
        if oversized.fetchone():
            raise ValueError('oversized checkpoint')
        # Stream rows in decision order. Never load a whole campaign into memory.
        for i, key, blob, metrics, chain, checksum in db.execute(
                'SELECT * FROM checkpoint ORDER BY step'):
            if (i != self._count or i >= len(self._plan) or key != self._plan[i]['id']):
                raise ValueError('missing or reordered checkpoint')
            if type(metrics) is not bytes:
                raise ValueError('invalid resource record')
            raw = _unpack(blob)
            expected = _digest(self._digest.encode(), _dump(self._plan[i]), raw)
            if chain != expected or checksum != _digest(expected.encode(), blob, metrics):
                raise ValueError('checkpoint integrity mismatch')
            _load(raw)
            _load(metrics)
            self._count += 1
            self._digest = expected
        if (self._count, self._digest) != (count, head):
            raise ValueError('partial or missing checkpoint')

    @property
    def policy(self) -> dict:
        return json.loads(self._policy)

    @property
    def count(self) -> int:
        return self._count

    @property
    def digest(self) -> str:
        return self._digest

    def append(self, job: dict, payload: dict, resources: dict) -> None:
        step = self._count
        if step >= len(self._plan) or _dump(job) != _dump(self._plan[step]):
            raise ValueError('duplicate or out-of-order campaign job')
        raw, metrics = _dump(payload), _dump(resources)
        # A nested mapping with numeric keys may sort differently after
        # serialization. Require a canonical round trip before committing.
        _load(raw)
        _load(metrics)
        blob = zlib.compress(raw, 1)
        chain = _digest(self._digest.encode(), _dump(job), raw)
        checksum = _digest(chain.encode(), blob, metrics)
        with self._transaction(write=True):
            self._db.execute('INSERT INTO checkpoint VALUES (?, ?, ?, ?, ?, ?)',
                             (step, job['id'], blob, metrics, chain, checksum))
            self._db.execute('UPDATE campaign SET completed=?, digest=?', (step+1, chain))
        self._count, self._digest = step+1, chain

    def _read(self, job_id, column):
        if type(job_id) is not str:
            raise ValueError('invalid job ID')
        with self._transaction():
            row = self._db.execute(f'SELECT {column} FROM checkpoint WHERE job_id=?',
                                   (job_id,)).fetchone()
        if row is None:
            raise ValueError('unknown or unfinished job')
        return row[0]

    def read(self, job_id: str) -> dict:
        return _load(_unpack(self._read(job_id, 'payload')))

    def resources(self, job_id: str) -> dict:
        return _load(self._read(job_id, 'resources'))

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
