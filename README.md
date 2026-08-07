# unified-inventory-rules

Canonical inventory business rules shared by `meridian-oss` and `vantage-net`.

Today this repository owns the **capacity rule**: how much bandwidth is still
sellable at a location or on a circuit, and how loaded that link is. Both
systems used to carry their own copy of that arithmetic and the two copies
disagreed — Meridian sold every unallocated Mbps, Vantage held back a
maintenance buffer. This repository is the single source of truth; the two
implementations here (C++ and Python) are pinned to the same golden vectors so
they cannot drift apart.

## The rule

```
available_capacity(total_mbps, allocated_mbps, maintenance_buffer_mbps = 0)
    = max(total_mbps - allocated_mbps - maintenance_buffer_mbps, 0)

utilization_pct(total_mbps, allocated_mbps, maintenance_buffer_mbps = 0)
    = (allocated_mbps + maintenance_buffer_mbps) * 100 / total_mbps
    = 0                                            when total_mbps <= 0
```

Semantics:

- **Maintenance buffer.** Bandwidth reserved for maintenance windows. It is not
  sellable, so it is subtracted from availability *and* counted as used when
  reporting utilization — a link that is 60% allocated with a further 15% held
  back reports 75%, not 60%.
- **Backward compatible.** The buffer defaults to `0`. Existing two-argument
  call sites keep compiling and keep producing exactly the numbers they produce
  today; a system adopting the rule only changes its output once it supplies a
  nonzero buffer.
- **Clamp to zero.** Availability is never negative. An over-subscribed link
  (allocated plus buffer exceeding total) reports `0` available, not a deficit.
- **No clamp on utilization.** Utilization is *not* capped at 100: an
  over-subscribed link reports above 100% so the condition stays visible.
  Presentation layers may clamp the width of a progress bar; the number itself
  is unclamped.
- **`total_mbps <= 0`.** Both a zero-capacity and a nonsensical negative-capacity
  link report `0%` utilization rather than dividing by zero.

### Rounding

The two languages deliberately differ, matching what each system already ships:

| Quantity | C++ | Python |
| --- | --- | --- |
| `available_capacity` | `int` — exact integer, no rounding | `int` — exact integer, no rounding |
| `utilization_pct` | `int` — integer division, **truncated** toward zero (`71` for 71.43) | `float` — **rounded to 2 decimals** (`71.43`) |

Vantage already reports utilization to two decimals and its API consumers
depend on that; Meridian already reports a whole-number percentage in its JSON
and dashboard. Unifying the two would be a visible, breaking change to one of
them, so the shared rule fixes the *arithmetic* and documents the presentation
difference instead. The golden vectors carry both forms
(`utilization_pct` and `utilization_pct_int`) and a Python test asserts the
integer form is exactly the truncation of the exact value, so the two can never
drift.

## Layout

| Path | What it is |
| --- | --- |
| `cpp/capacity.h`, `cpp/capacity.cpp` | C++ implementation. Vendored into Meridian's build. |
| `cpp/test_vectors.cpp` | C++ golden-vector runner. |
| `oss_capacity/capacity.py` | Python implementation. Installed as the `oss-capacity` package. |
| `oss_capacity/capacity_vectors.json` | The shared golden vectors, packaged so both languages read one file. |
| `tests/test_vectors.py` | pytest golden-vector suite. |

## C++ API

```cpp
#include "capacity.h"

int available_capacity(int total_mbps, int allocated_mbps, int maintenance_buffer_mbps = 0);
int utilization_pct(int total_mbps, int allocated_mbps, int maintenance_buffer_mbps = 0);
```

The signatures match Meridian's previous ones with the buffer appended and
defaulted, so vendoring the files in is a drop-in replacement.

## Python API

```python
from oss_capacity import available_capacity, utilization_pct, site_capacity

available_capacity(1000, 600, 150)  # 250
utilization_pct(1000, 600, 150)     # 75.0
site_capacity({"total_capacity_mbps": 1000, "allocated_mbps": 600, "maintenance_buffer_mbps": 150})
# {"total_mbps": 1000, "allocated_mbps": 600, "maintenance_buffer_mbps": 150,
#  "available_mbps": 250, "utilization_pct": 75.0}
```

`site_capacity` reads a site/location document, defaulting each missing field to
`0`, and returns the five-key summary Vantage's API already returns. The API is
identical to the `app/inventory/capacity.py` module it replaces.

Install:

```bash
pip install "oss-capacity @ git+https://github.com/joannayang371/unified-inventory-rules.git"
```

## Golden vectors

`oss_capacity/capacity_vectors.json` holds the inputs (`total`, `allocated`,
`buffer`) and the expected `available_mbps`, `utilization_pct` (2-decimal float)
and `utilization_pct_int` (truncated integer). The C++ runner and the pytest
suite both load this one file, so the two implementations are provably in sync:
a change to either implementation that is not matched by the other fails.

```bash
make test      # builds and runs the C++ runner, then pytest
```

or separately:

```bash
make && bin/test_vectors oss_capacity/capacity_vectors.json
pytest -q
```

## Consumers

- `meridian-oss` — vendors `cpp/capacity.{h,cpp}` into its `Makefile` build and
  reads a `BUFFER_MBPS` column from `data/locations.csv`.
- `vantage-net` — depends on the `oss-capacity` package;
  `app/inventory/capacity.py` re-exports these functions.
