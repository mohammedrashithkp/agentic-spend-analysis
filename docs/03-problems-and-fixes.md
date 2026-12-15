# Problems encountered and how each was fixed

Real failures from development. Each one shaped a design decision.

## 1. Smart App Control blocked pandas native DLLs

Windows 11's Smart App Control prevented pandas from importing: `ImportError: DLL load failed while importing join: An Application Control policy has blocked this file.`

**Fix:** turned SAC off temporarily, confirmed the import worked, turned it back on afterwards. On Windows 11 26H2 the toggle is reversible without reinstalling the OS.

## 2. Pandas source build failed under Smart App Control

An attempt to downgrade pandas to 2.2.3 fell back to a source build that tried to run the unsigned `meson` build tool — blocked with `WinError 4551`.

**Fix:** with SAC off, the pre-built wheel installed cleanly.

## 3. Mixed-case category labels in the CSV

The generator produced inconsistent category casing: `IT HARDWARE` uppercase, `Travel`/`Consulting` title case.

**Fix:** `load_spend()` normalizes category names via an uppercase lookup table (`CATEGORY_CANON`) — every downstream aggregation sees canonical names.

## 4. Tail spend returned zero suppliers

The `tail_spend` tool correctly returned zero because the synthetic generator had a bug — all 60 tail rows collapsed to one supplier (`LocalVendor12`, total ₹2,11,057 — above the ₹1,00,000 threshold).

**Fix:** corrected `TAIL_SUPPLIERS` in `gen_data.py`, regenerated, confirmed 12 tail suppliers with totals under ₹1,00,000.

**Lesson:** trust the discrepancy, not the output. A known property in the data — 12 tail suppliers under ₹1,00,000 — was not found. That is a signal to investigate, not accept.

## 5. qwen2.5:3b turned "1.2 lakh rupees" into `1.2`

During Step 1 capability testing, `with_structured_output` returned `savings_estimate=1.2` when asked to estimate savings in lakh rupees — silently accepting the wrong unit.

**Fix:** made the synthesizer treat every number as a string and only cite numbers that appear in DATA; all arithmetic lives in Python.

## 6. "Policy on contract compliance" misrouted to analytics

The planner's keyword scoring produced a 2-2 tie (`contract` + `compliance` for analytics; `policy` + `what is our` for policy), and analytics was the default.

**Fix:** added `POLICY_INTENT_PATTERNS` — explicit intent phrasing ("what is our policy", "policy on", "what is the limit") always overrides topic vocabulary.

## 7. `synthesizer_node` called `_build_analytics_prompt` with 3 arguments

After a copy/paste, the call site had an extra argument and used the plural key `analytics_results` instead of singular `analytics_result`. The `TypeError` masked a deeper problem — `state.get("analytics_results")` returned `None`, so the model received `{}` as DATA and reported "data set is empty".

**Fix:** standardized on singular `analytics_result` across writer, schema, and reader.

## 8. Pydantic warning from `default_factory=list`

`Field(default_factory=list)` produced a JSON schema warning under LangChain's `with_structured_output`. A separate `default=list` bug set the default to the `list` class itself instead of an empty list.

**Fix:** made all four `Brief` fields required — the model must produce them, and Pydantic raises loudly if it does not.

## 9. False superlatives in the analytics brief

The model produced three different "highest" claims for Consulting, Travel, and Marketing in the same brief. The numbers were grounded — every figure existed in DATA — but the comparisons were wrong.

**Fix:** added `ranked_by_off_contract_pct` and `ranked_by_off_contract_spend` to the tool output, and prompt rules that a superlative is only valid if it matches rank 1 in an explicit ranked list.

**Lesson:** numbers-grounded ≠ claim-grounded. Comparisons, ranks, and thresholds must also live in Python.

## 10. Cross-join hallucination

The model attached `LocalVendor01/02` from `tail_spend.examples` to "Travel maverick spenders" — a relationship that does not exist in any tool output.

**Fix:** prompt rule "a finding must be traceable to one field; do not combine fields from different tool outputs."

## 11. `TypedDict` did not catch the key-name mismatch

Because `TypedDict` only exists for static type checkers and Python treats the state as a plain `dict` at runtime, the plural/singular mismatch caused a silent failure instead of an error.

**Fix:** standardized key names across state schema, writer, and reader; added `__init__.py` markers to both `app/` and `tests/` packages.