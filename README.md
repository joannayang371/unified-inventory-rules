# unified-inventory-rules

Canonical inventory business rules shared by
[meridian-oss](https://github.com/joannayang371/meridian-oss) and
[vantage-net](https://github.com/joannayang371/vantage-net).

## Available capacity

The single source of truth for how much of a link is sellable. This is
Vantage's rule, adopted as the standard for both apps:

```
available = total - allocated - maintenance_buffer
```

The **maintenance buffer** is capacity reserved for planned work and failover
headroom. It is never offered to customers, so it is subtracted before any
serviceability quote. `maintenance_buffer` defaults to `0` for callers (e.g.
per-circuit or per-site rollups) that do not track a buffer, which gives plain
`total - allocated`.

Both the Python and C++ implementations are kept byte-for-byte equivalent so
the two apps produce identical numbers for the same inputs. Example: RIV-01 with
`total=1000, allocated=600, maintenance_buffer=150` is `250` Mbps available in
both apps.

## Python

Installable package `inventory_rules`:

```python
from inventory_rules import available_capacity, utilization_pct

available_capacity(1000, 600, 150)  # -> 250
```

Install (e.g. in a consumer's `requirements.txt`):

```
unified-inventory-rules @ git+https://github.com/joannayang371/unified-inventory-rules.git
```

Run the tests:

```bash
pip install -e ".[dev]" && pytest -q
```

## C++

Header-based library under `include/`, compiled from `src/capacity.cpp`:

```cpp
#include "inventory_rules/capacity.h"
inventory_rules::available_capacity(1000, 600, 150);  // -> 250
```

Consumers add `-Iinclude` (typically via a git submodule) and compile
`src/capacity.cpp`. Run the tests:

```bash
make test
```
