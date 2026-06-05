"""Static checks (Z0 guards) for RIG App Studio.

Deterministic, no-LLM lints that protect the det/prob boundary defined in
docs/iqrsqpi/02-spec/02-det-prob-boundary.md. These checks are part of the Z0
control path themselves: they must never import an AI client.
"""
