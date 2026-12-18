"""Durable synthetic-attempt journal. No credentials, payloads or approval tokens.

This journal supports offline workflow qualification only. Its namespace cannot
be used as evidence of live execution. SQLite serializes cooperating writers;
it does not provide server idempotency or cross-host dispatch protection.
"""
import re
import sqlite3
from pathlib import Path

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_guard as G

STATES = frozenset({'dispatch_intent', 'reconciliation_required', 'verified',
                    'already_withdrawn', 'conflict', 'failed', 'preservation_unverified'})


class Journal:
    def __init__(self, path, *, project_root):
        root, path = Path(project_root), Path(path)
        C.require(root.is_dir() and root.name != '_template', 'Existing private project required')
        C.require(not root.is_symlink() and not path.is_symlink(), 'Symlink journal paths forbidden')
        root = root.resolve()
        C.require(path.parent.is_dir(), 'Create the run directory before opening the journal')
        resolved = path.resolve()
        C.require(resolved.is_relative_to(root / 'state' / 'runs'), 'Journal must be under project state/runs')
        # Reject intermediate symlinks even when their destination remains inside.
        for parent in (path.parent, *path.parents):
            C.require(not parent.is_symlink(), 'Symlink journal paths forbidden')
        self.path = resolved
        self.db = sqlite3.connect(str(resolved), timeout=5, isolation_level=None)
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS attempts '
                        '(target TEXT PRIMARY KEY, proposal TEXT NOT NULL, state TEXT NOT NULL, '
                        'observed TEXT NOT NULL, outcome TEXT, dispatch TEXT NOT NULL, started TEXT NOT NULL)')
        resolved.chmod(0o600)

    def close(self):
        self.db.close()

    @staticmethod
    def key(environment, ident):
        C.identifier(ident, 'target ID')
        return I.digest({'namespace': 'offline_simulation_v1',
                         'origin': G.origin(environment), 'id': ident})

    def reserve(self, environment, ident, proposal, *, now, dispatch_fingerprint):
        C.require(isinstance(proposal, str) and re.fullmatch('[a-f0-9]{64}', proposal),
                  'Proposal fingerprint required')
        G.timestamp(now)
        C.require(isinstance(dispatch_fingerprint, str) and re.fullmatch('[a-f0-9]{64}', dispatch_fingerprint),
                  'Exact synthetic dispatch fingerprint required')
        try:
            self.db.execute('INSERT INTO attempts VALUES (?, ?, ?, ?, NULL, ?, ?)',
                            (self.key(environment, ident), proposal, 'dispatch_intent', now, dispatch_fingerprint, now))
        except sqlite3.IntegrityError:
            raise C.ContractError('Target already reserved or attempted; reconcile without replay') from None

    def record(self, environment, ident, proposal, *, state, now, outcome):
        C.require(state in STATES - {'dispatch_intent'}, 'Invalid terminal/reconciliation state')
        C.require(outcome in {'withdrawal_readback_matches', 'version_conflict', 'request_failed',
                             'withdrawn_observed_submission_unconfirmed', 'outcome_unknown',
                             'withdrawal_not_confirmed', 'invalid_evidence', 'already_withdrawn',
                             'already_withdrawn_readback_unverified'}, 'Unknown sanitized outcome')
        G.timestamp(now)
        previous = self.get(environment, ident)
        C.require(previous is not None and G.timestamp(now) >= G.timestamp(previous['observedAt']),
                  'Journal time cannot move backward')
        cursor = self.db.execute(
            'UPDATE attempts SET state=?, observed=?, outcome=? '
            'WHERE target=? AND proposal=? AND state IN (?, ?, ?)',
            (state, now, outcome, self.key(environment, ident), proposal,
             'dispatch_intent', 'reconciliation_required', 'preservation_unverified'))
        C.require(cursor.rowcount == 1, 'Missing, mismatched or finalized attempt; no rewrite/replay')

    def get(self, environment, ident):
        row = self.db.execute('SELECT proposal,state,observed,outcome,dispatch,started FROM attempts WHERE target=?',
                              (self.key(environment, ident),)).fetchone()
        return None if row is None else dict(zip(('proposal', 'state', 'observedAt', 'outcome',
                                                 'dispatchFingerprint', 'startedAt'), row))
