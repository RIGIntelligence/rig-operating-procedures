"""packet_store.py — append-only, hash-chained packet ledger (Phase 1 spine).

A mission accumulates packets in order (IntentPacket -> ... -> ProofPacket). The store writes
each typed packet to `<mission>/<PacketName>.json` and records an append-only chain in
`<mission>/.rig/packet_chain.json`. Each chain link binds:

    chainSha256 = sha256(canonical({ seq, packet, filename, packetSha256, previous }))

where `packetSha256` is the canonical hash of the packet's content and `previous` is the prior
link's `chainSha256` (None at genesis). This is the SAME tamper-evident pattern as proof.py's
self-hash, over the SAME canonical form (`proof._canonical_json`, via BasePacket) — REUSED,
not forked (L3).

Two tamper classes are both caught by `verify_chain()`:
  1. a packet file's *content* changed  -> its recomputed packetSha256 != the recorded one.
  2. a ledger entry changed             -> its recomputed chainSha256 != the stored one,
     or the prev-linkage breaks.
Reformatting a packet file (indentation only) is NOT a false positive: the hash is over the
canonical (re-parsed) form, so only a *semantic* change flips a link RED.

Append-only: re-appending a packet name already in the chain raises — no silent overwrite.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Optional

from ..proof import _canonical_json  # REUSE the one canonical form (L3)
from .v1 import BasePacket, PACKET_BY_FILENAME, PACKET_BY_NAME

LEDGER_REL_PATH = ".rig/packet_chain.json"
LEDGER_SCHEMA_VERSION = "rig-packet-chain/1"


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _link_sha256(entry: dict[str, Any]) -> str:
    """Hash of a chain link over its canonical form, excluding the chainSha256 field itself."""
    minus = {k: v for k, v in entry.items() if k != "chainSha256"}
    return _sha256_text(_canonical_json(minus))


def _model_for_filename(filename: str) -> Optional[type[BasePacket]]:
    model = PACKET_BY_FILENAME.get(filename)
    if model is not None:
        return model
    if filename.endswith(".json"):
        return PACKET_BY_NAME.get(filename[: -len(".json")])
    return None


def default_filename(packet: BasePacket) -> str:
    """`IntentPacket` -> `IntentPacket.json` (the `packet` discriminator drives the name)."""
    name = getattr(packet, "packet")
    return f"{name}.json"


class PacketStore:
    """Append-only, hash-chained store for one mission directory."""

    def __init__(self, mission_dir: str | Path) -> None:
        self.mission_dir = Path(mission_dir)
        self.ledger_path = self.mission_dir / LEDGER_REL_PATH

    # ── ledger I/O ──────────────────────────────────────────────────────────────────────
    def _load_ledger(self) -> dict[str, Any]:
        if not self.ledger_path.exists():
            return {"schemaVersion": LEDGER_SCHEMA_VERSION, "entries": []}
        return json.loads(self.ledger_path.read_text(encoding="utf-8"))

    def _write_ledger(self, ledger: dict[str, Any]) -> None:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(
            json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    def entries(self) -> list[dict[str, Any]]:
        return list(self._load_ledger().get("entries", []))

    def head(self) -> Optional[str]:
        entries = self.entries()
        return entries[-1]["chainSha256"] if entries else None

    def packet_names(self) -> list[str]:
        return [e["packet"] for e in self.entries()]

    # ── append ──────────────────────────────────────────────────────────────────────────
    def append(self, packet: BasePacket, *, filename: Optional[str] = None) -> dict[str, Any]:
        """Write the packet file and append its chain link. Append-only: raises if this
        packet name is already in the chain."""
        ledger = self._load_ledger()
        entries: list[dict[str, Any]] = ledger.setdefault("entries", [])
        ledger.setdefault("schemaVersion", LEDGER_SCHEMA_VERSION)

        name = getattr(packet, "packet")
        if any(e["packet"] == name for e in entries):
            raise ValueError(f"append-only violation: {name} already in chain")

        fname = filename or default_filename(packet)
        self.mission_dir.mkdir(parents=True, exist_ok=True)
        (self.mission_dir / fname).write_text(
            json.dumps(packet.to_packet_dict(), indent=2) + "\n", encoding="utf-8"
        )

        previous = entries[-1]["chainSha256"] if entries else None
        entry: dict[str, Any] = {
            "seq": len(entries),
            "packet": name,
            "filename": fname,
            "packetSha256": packet.packet_sha256(),
            "previous": previous,
        }
        entry["chainSha256"] = _link_sha256(entry)
        entries.append(entry)
        self._write_ledger(ledger)
        return entry

    # ── verify ──────────────────────────────────────────────────────────────────────────
    def verify_chain(self) -> list[str]:
        """Recompute every link from the packet files + ledger. Returns failure strings
        (empty list == chain verified). Any semantic tamper (packet content or ledger entry)
        or broken prev-linkage flips a link RED."""
        failures: list[str] = []
        if not self.ledger_path.exists():
            return ["packet_chain.json: missing (no chain to verify)"]

        try:
            ledger = self._load_ledger()
        except json.JSONDecodeError as exc:
            return [f"packet_chain.json: invalid JSON: {exc}"]

        entries = ledger.get("entries", [])
        prev_chain: Optional[str] = None
        for i, entry in enumerate(entries):
            tag = f"link {i} ({entry.get('packet', '?')})"

            if entry.get("seq") != i:
                failures.append(f"{tag}: seq {entry.get('seq')!r} != position {i}")
            if entry.get("previous") != prev_chain:
                failures.append(f"{tag}: previous linkage broken")

            # 1. packet-content tamper: re-parse the file, recompute its canonical hash.
            fname = entry.get("filename", "")
            fpath = self.mission_dir / fname
            if not fpath.exists():
                failures.append(f"{tag}: packet file {fname!r} missing")
            else:
                model = _model_for_filename(fname)
                if model is None:
                    failures.append(f"{tag}: no typed model for {fname!r}")
                else:
                    try:
                        loaded = model.model_validate_json(fpath.read_text(encoding="utf-8"))
                        recomputed = loaded.packet_sha256()
                    except Exception as exc:  # invalid shape is itself a tamper signal
                        failures.append(f"{tag}: packet file no longer valid: {exc}")
                    else:
                        if recomputed != entry.get("packetSha256"):
                            failures.append(f"{tag}: packet content tampered (sha mismatch)")

            # 2. ledger-entry tamper: recompute the link hash over its canonical form.
            recomputed_link = _link_sha256(entry)
            if recomputed_link != entry.get("chainSha256"):
                failures.append(f"{tag}: chain link tampered (sha mismatch)")

            prev_chain = entry.get("chainSha256")

        return failures


__all__ = ["PacketStore", "LEDGER_REL_PATH", "LEDGER_SCHEMA_VERSION", "default_filename"]
