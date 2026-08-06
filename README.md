# unified-inventory-rules

Canonical inventory business rules shared by
[meridian-oss](https://github.com/joannayang371/meridian-oss) and
[vantage-net](https://github.com/joannayang371/vantage-net).

## Available capacity

The single source of truth for how much of a link is sellable. It follows
Vantage's standard — a link reserved for maintenance is not spare capacity, so
the maintenance buffer is withheld on top of what is already allocated:

```
available = total - allocated - maintenance_buffer
```

Callers with no maintenance buffer (e.g. per-circuit roll-ups) leave it at 0,
which reduces to `total - allocated`.

Both language ports live here and are kept in lockstep:

| Consumer | Language | Import |
| --- | --- | --- |
| vantage-net | Python | `from inventory_rules import available_capacity, utilization_pct` |
| meridian-oss | C++ | `#include "inventory_rules/capacity.h"` (namespace `inventory_rules`) |

### Python

```python
from inventory_rules import available_capacity, utilization_pct

available_capacity(1000, 600, 150)  # -> 250
utilization_pct(1000, 600, 150)     # -> 75.0
```

Tests: `pip install pytest && pytest`.

### C++

Header-and-source under `cpp/inventory_rules`. Consumers add `cpp/` to their
include path and compile `cpp/inventory_rules/capacity.cpp`.

```cpp
#include "inventory_rules/capacity.h"
inventory_rules::available_capacity(1000, 600, 150);  // -> 250
inventory_rules::utilization_pct(1000, 600, 150);     // -> 75.0
```

Tests: `make -C cpp test`.

## Consuming this repo

Both apps pull this in as a git submodule so the rule has one home:

```bash
git submodule add https://github.com/joannayang371/unified-inventory-rules.git third_party/unified-inventory-rules
```
