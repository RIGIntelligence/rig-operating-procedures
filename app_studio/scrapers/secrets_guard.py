"""scrapers/secrets_guard.py — the rig-secrets HARD-BLOCK (the breach-prevention gate).

This is the single, fail-closed denylist that prevents secret-bearing repositories
from ever entering the corpus. It guards the breach the repo-indexer source opens:
indexing a LOCAL git clone could otherwise slurp ``rig-secrets`` / ``RIG-Vault``
into a RAG store that later surfaces, verbatim, inside a generated app.

Posture (mirrors corpus/gev.py ``license_ok`` exactly — one honesty contract):
  - ``is_blocked(repo)`` is a PURE, deterministic predicate. No LLM, no I/O, no
    network, no DB. Same input → same output.
  - It is FAIL-CLOSED for the named sensitive repos and ANY path that contains a
    blocked segment: a clone at ``~/clones/rig-secrets`` and a nested
    ``vendor/RIG-Vault/...`` both match. Matching is case-insensitive and
    segment-aware so ``rig-secrets-public-notes`` is matched by the substring rule
    too (conservative: a near-name is blocked, not waved through).
  - The denylist is a module-level frozenset so the plant — *remove an entry and the
    block test goes RED* — is a one-line, provable change. There is no soft override,
    no env flag, no "allow just this once" path. A blocked repo is blocked.

The indexer (scrapers/repo_indexer.py) calls ``assert_not_blocked`` before reading a
single file from a clone; a blocked repo raises ``BlockedRepoError`` and yields zero
records. Read-only-on-clones is enforced there (the indexer only ever opens files for
read), but the *gate* lives here so it is testable without touching the filesystem.
"""
from __future__ import annotations

import re

# The HARD denylist. Normalized lowercase tokens. A repo whose name OR any path
# segment matches one of these (case-insensitively, as a contained token) is
# BLOCKED from indexing — no score, no override, no exception.
#
# These are the secret-bearing stores the doctrine names explicitly. The list is
# the single source of truth for the block; the non-vacuity test plants against
# it (remove "rig-secrets" → test_rig_secrets_blocked goes RED).
RIG_SECRETS_DENYLIST = frozenset({
    "rig-secrets",
    "rig_secrets",
    "rigsecrets",
    "rig-vault",
    "rig_vault",
    "rigvault",
    ".rig",          # the local credential dir (~/.rig holds recall.env etc.)
    "secrets",       # a bare secrets/ store
    "vault",         # a bare vault/ store
    "credentials",
    "dotenv",
})

# Tokens that, if present anywhere, indicate a secret-bearing artifact even when
# the repo name itself is innocuous (defense in depth; still pure/deterministic).
_SECRET_FILE_MARKERS = frozenset({
    ".env",
    "id_rsa",
    "id_ed25519",
    ".pem",
    ".p12",
    "secring",
})


class BlockedRepoError(Exception):
    """Raised when an indexer is asked to read a denylisted (secret-bearing) repo."""

    def __init__(self, identifier: str, matched: str):
        self.identifier = identifier
        self.matched = matched
        super().__init__(
            f"HARD-BLOCK: refusing to index '{identifier}' "
            f"(matched denylisted token '{matched}')"
        )


def _segments(identifier: str) -> list[str]:
    """Split a repo name or path into lowercase, normalized segments.

    'org/RIG-Secrets', '~/clones/rig_secrets/sub', and 'RIG-Vault' all reduce to
    segment lists that expose the blocked token. Splits on path and org separators.
    """
    s = (identifier or "").strip().lower()
    # Split on any of: / \ : whitespace — covers org/repo, fs paths, and URLs.
    parts = re.split(r"[\\/:\s]+", s)
    return [p for p in parts if p]


def matched_block_token(identifier: str) -> str | None:
    """Return the denylist token that blocks ``identifier``, or None if it is clean.

    Pure function. A token matches when:
      - it equals a path/name segment exactly, OR
      - it appears as a substring of a segment (so 'rig-secrets-notes' is caught), OR
      - it is a secret-file marker contained anywhere in the identifier.
    """
    if not identifier:
        return None
    s = identifier.strip().lower()
    segs = _segments(identifier)

    # Deterministic + most-specific-first: a frozenset has no stable order, so we
    # sort the candidate tokens longest-first. That makes the reported reason the
    # specific store ('rig-secrets') rather than a generic substring ('secrets'),
    # and the result is reproducible regardless of set iteration order.
    for token in sorted(RIG_SECRETS_DENYLIST, key=len, reverse=True):
        for seg in segs:
            if token == seg or token in seg:
                return token

    for marker in sorted(_SECRET_FILE_MARKERS, key=len, reverse=True):
        if marker in s:
            return marker

    return None


def is_blocked(identifier: str) -> bool:
    """True iff ``identifier`` (a repo name, org/repo, path, or URL) is denylisted.

    The HARD gate. Fail-closed: when in doubt about a near-name, it blocks.
    """
    return matched_block_token(identifier) is not None


def assert_not_blocked(identifier: str) -> None:
    """Raise BlockedRepoError if ``identifier`` is denylisted; return None otherwise.

    The indexer calls this BEFORE opening any file from a clone. There is no
    bypass argument by design — a blocked repo cannot be force-indexed.
    """
    token = matched_block_token(identifier)
    if token is not None:
        raise BlockedRepoError(identifier, token)


__all__ = [
    "RIG_SECRETS_DENYLIST",
    "BlockedRepoError",
    "is_blocked",
    "matched_block_token",
    "assert_not_blocked",
]
