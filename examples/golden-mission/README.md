# Golden mission — the whole governed loop, all-green

A complete RIG Operating Procedures mission that drives the packet chain to a sealed state where
`rigapp enforce` is **ALL GREEN** across every gate:

```
chain · harness · doctrine · self_verify · governance · energy_plan  → all PASS
```

It carries the full v1000 packet chain (Intent → Question[≥3 grill] → Research → Spec → UX → Plan →
TestPlan → EvolveRoute → Proof + DoneContract), a B3 plan that declares a tested rollback (clears the
energy gate's boolean rule), the B3 governance set (ThreatModel + Release), and distinct provenance
(generator≠verifier).

## Reproduce
The `.rig/` hash chain is a build artifact (gitignored). Rebuild + enforce:
```bash
python3 -c "from app_studio.process.iqrsqpi import run_loop; run_loop('examples/golden-mission')"
python3 -m app_studio.rigapp enforce --dir examples/golden-mission   # all gates PASS
```
Editing any sealed packet flips `chain` (and `doctrine`) RED — the chain is content-bound.

## Honest scope
`enforce` runs the v1000 harness (grill ≥3, critical-set, packet order, ProofPacket) — which passes.
The SEPARATE critical-process VISUAL-proof seal (g12, `rigapp critical prove`) is honestly
UNAVAILABLE here because it needs a live built app + browser capture; that is the only thing between
this and a visually-sealed mission, and it is data/app-dependent, not code. `enforce` never fakes it.
