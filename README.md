# unified-inventory-rules

Canonical inventory business rules shared by meridian-oss and vantage-net.

Both platforms run a sales feasibility app that answers the same question — can this customer
location carry the bandwidth we are quoting? They used to answer it with their own local
arithmetic and disagreed. The rule now lives here once, and both apps call it.

## Available capacity

```
available = max(total - allocated - maintenance_buffer, 0)
utilization_pct = round((allocated + maintenance_buffer) * 100 / total, 2)
can_support(requested) = available >= requested
```

Capacity reserved for maintenance windows is not sellable, so the buffer is withheld before
quoting. Full definition and the conformance suite: [`spec/capacity.md`](spec/capacity.md).

## Layout

| Path | Contents |
| --- | --- |
| `spec/capacity.md` | the rule, in prose |
| `spec/capacity_cases.csv` | conformance cases, exercised by every implementation |
| `python/unified_inventory_rules/` | Python implementation (consumed by vantage-net) |
| `cpp/include/`, `cpp/src/` | C++ implementation (consumed by meridian-oss) |

The two ports are kept in step by running the same `spec/capacity_cases.csv` in both test
suites, including the half-up rounding of `utilization_pct`.

## Use it

Python:

```bash
pip install "unified-inventory-rules @ git+https://github.com/joannayang371/unified-inventory-rules@main#subdirectory=python"
```

```python
from unified_inventory_rules import available_capacity, can_support, utilization_pct
```

C++ — vendor the repo as a submodule and compile `cpp/src/capacity.cpp` with `cpp/include` on
the include path:

```bash
git submodule add https://github.com/joannayang371/unified-inventory-rules third_party/unified-inventory-rules
```

```cpp
#include "unified_inventory_rules/capacity.h"
```

## Tests

```bash
pip install ./python pytest && pytest -q python/tests   # Python conformance
make test                                               # C++ conformance
```
