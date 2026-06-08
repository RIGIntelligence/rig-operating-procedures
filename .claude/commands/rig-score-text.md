---
description: Score a raw artifact through the 40-engine Deviate System from its TEXT (deterministic, or --llm live).
---
`rigapp deviate score-text --file <artifact.md> [--mode quick|standard|doctrine] [--tier ...] [--llm]`

Extracts each engine's features from the text (deterministic lexical proxy, or a live LLM judgment with
`--llm` — honest fallback to deterministic on any failure, source always labelled), runs Cognitive+Nature
+ RIG-L + detonation. Generic prose blocks (RIG-L < 3); specific/mechanistic work passes. `extractionSource`
says which path produced the numbers. Physics state gates score only on supplied state features.
