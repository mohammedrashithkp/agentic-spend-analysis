# Data and project layout

## Project layout

```
spend-agent/
├── README.md                 # short pointer to docs/
├── requirements.txt          # frozen environment
├── app/
│   ├── __init__.py
│   ├── state.py              # TypedDict AgentState, Pydantic Brief
│   ├── tools.py              # deterministic Pandas analytics (6 pure functions)
│   ├── nodes.py              # planner, analytics, policy, synthesizer, approval
│   ├── graph.py              # StateGraph wiring with conditional edges
│   └── main.py               # CLI + human approval gate
├── data/
│   └── spend.csv             # synthetic spend data (240 rows, seeded)
├── policies/
│   └── procurement_policy.md # RAG corpus (5 sections)
├── scripts/
│   └── gen_data.py           # reproducible data generator
├── tests/
│   ├── test_tools_spend.py   # tool-level validation
│   ├── test_nodes.py         # deterministic node tests
│   └── test_synthesizer.py   # LLM synthesis tests
└── docs/
    ├── 00-overview.md
    ├── 01-architecture.md
    ├── 02-design-decisions.md
    ├── 03-problems-and-fixes.md
    ├── 04-limitations.md
    └── 05-data-and-layout.md  # this file
```

## Data

`data/spend.csv` is **synthetic** — 240 rows, seeded RNG (seed 42) — safe to use with any LLM, including cloud APIs with data-usage terms.

### Schema

| Column | Type | Purpose |
|---|---|---|
| `invoice_id` | int | Unique identifier |
| `supplier` | str | 15 strategic + 12 tail suppliers |
| `category` | str | 5 categories, mixed case by design |
| `quantity` | int | Units purchased |
| `unit_price` | int | Per-unit price (INR) |
| `amount` | int | `quantity × unit_price` |
| `site` | str | Mumbai, Delhi, Bangalore, Kolkata |
| `contract_flag` | bool | On-contract vs maverick spend |

### Planted signals

The generator deliberately plants signals the tools should find — this lets you validate the tools against known ground truth before trusting them on unknown data.

| Signal | Value | What it validates |
|---|---|---|
| **Top-3 supplier concentration** | 63.7% — Apex Advisory, BrightPath, StratEdge | `spend_by_supplier` |
| **Tail spend** | 12 suppliers, ₹2.08 L total — all `LocalVendor01`–`LocalVendor12`, all off-contract | `tail_spend` |
| **Maverick spend > 10%** | 4 of 5 categories flagged (Consulting, IT Hardware, Marketing, Travel) | `contract_compliance` |
| **Price spread** | 300%–10,313% per category | `price_variance` |

A generated `LocalVendor12`-only collapse (a real bug we hit — see `03-problems-and-fixes.md`) was caught precisely because the expected 12 tail suppliers were not there. **Trust the discrepancy, not the output.**

### Why synthetic

- **Zero privacy risk** — safe to feed to any LLM, including cloud APIs
- **Full control** — guarantees the tools find real signals to report
- **Reproducible** — seeded RNG means anyone can regenerate the exact dataset
- **Fast** — 5 minutes vs 15–20 minutes for downloading and field-mapping a public CSV

The schema maps to real procurement exports (EU TED, USAspending, UK council GPC). The ingestion layer is source-agnostic — swap the CSV and the tools still work.

## Policy document

`policies/procurement_policy.md` is a prototype extract written for the demo — five sections:

1. **Purchase Order Approval Limits**
2. **Preferred Suppliers**
3. **Tail Spend**
4. **Contract Compliance**
5. **Savings Validation**

Each section maps to a tool output — this coherence is what makes the RAG useful rather than decorative:

| Policy section | Matches tool | Threshold |
|---|---|---|
| Tail Spend | `tail_spend` | ₹1,00,000 per supplier |
| Contract Compliance | `contract_compliance` | 10% off-contract per category |
| Purchase Order Approval Limits | (policy branch only) | ₹50,000 / ₹5,00,000 |

When the synthesizer cites a policy section alongside a tool result, the grounding is coherent.

## Key numbers for the demo

| Fact | Value |
|---|---|
| Total spend | ₹11.17 Cr across 27 suppliers |
| Top-3 concentration | 63.7% (Apex Advisory 25.5%, BrightPath 23.7%, StratEdge 14.5%) |
| Tail spend | ₹2.08 L across 12 suppliers (0.19%) |
| Flagged maverick categories | Consulting, IT Hardware, Marketing, Travel |
| Top maverick % | Marketing 26.65% |
| Top maverick absolute | Consulting ₹81.9 L |
| Savings estimate | ₹7.84 L point (band ₹4.7 L – ₹9.4 L) |

## The core lesson

**A small language model can phrase numbers, but it cannot reliably compare them, infer relationships between tool outputs, or follow negative instructions.** Every operation where correctness matters — arithmetic, ranking, thresholding, cross-join prevention — must live in deterministic Python. The LLM's job is purely linguistic.