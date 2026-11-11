# fixed_surface: benchmark-agnostic fixed tool surface for arm A1 (AUTH-037, Stage 0 implementation preparation)
`fixed_surface.py`: `FixedSurface(definitions, core_names, executor, k=3)`. The model sees a constant tools array (core sorted by name, `search_tools`, `call_tool`); a search returns the full
definitions of the top k BM25 matches as text; any tool is called through `call_tool(name, arguments)`. Definitions are copied on construction; `assert_request_tools(tools)` hashes the array the
harness is about to send (V5-R12); malformed model input never raises and is counted; an executor exception is returned as the tool's result. Counters (`failure_counts()`): direct calls of discovered
tools (the likeliest wrapper failure; the error names `call_tool`), unknown names, bad arguments, executor errors, undiscovered calls, calls that reached the executor: inputs to the pilot's
wrapper-failure share. `shown`/`called`/`recall(needed)` give the recall diagnostic. The executor is supplied by an adapter; nothing here knows AppWorld, a model client or a price.
Not included on purpose: the V5-R17 stop, memory seeding, any benchmark adapter.
`test_fixed_surface.py`: 19 tests with a fake executor, including mutation of the caller's definitions, the request-body guard, malformed input, nested JSON-string arguments, executor exceptions, and a
scripted session from surface to usage rows to bill to estimators. The usage adapter `row_from_usage` is in `../bill_analysis/loaders.py`.
Stored-data check (AppWorld-specific, outside this package): `../check_fixed_surface_against_p1.py` replays the model's recorded queries from P1's no-memory runs and shows the class reproduces the set P1
discovered in 78 of 78 sessions. That validates the ranker, k = 3 and the discovered set; **text results through `call_tool` have never run on real tasks**.
Status: preparation only. No harness, no run, no adapter; those wait for the benchmark, route and model decisions (`18-e2e-readiness.md` sections 12 and 13).
