---
description: §8 Outcome Observer — record a quality prediction, attach the realized outcome, observe Brier drift.
---
Close the learning loop. `rigapp deviate outcome record --mission M --artifact A --rigl 6.4` logs a
prediction; later `... outcome realize --mission M --artifact A --realized 1|0` attaches what actually
happened; `... outcome observe` aggregates a Brier score + a re-tune signal (overconfident → be more
conservative; underconfident → relax). Realized outcomes are yours to supply — never fabricated.
