# unified-inventory-rules

Canonical inventory business rules shared by **meridian-oss** and **vantage-net**.

The available-capacity rule used by both sales-feasibility apps lives here so the
two apps can no longer drift apart. The rule withholds a maintenance buffer:

```
available = total - allocated - maintenance_buffer   (never negative)
utilization = (allocated + maintenance_buffer) / total
```

Both a Python and a C++ implementation are provided from the same specification.

## Python

```bash
pip install -e ".[dev]"
pytest -q
```

```python
from unified_inventory_rules import available_capacity, utilization_pct

available_capacity(1000, 600, 150)  # -> 250
utilization_pct(1000, 600, 150)     # -> 75.0
```

Consumed by vantage-net via a git dependency in `requirements.txt`.

## C++

Header-and-source pair under `cpp/unified_inventory_rules/`:

```cpp
#include "unified_inventory_rules/capacity.h"
unified_inventory_rules::available_capacity(1000, 600, 150);  // -> 250
```

```bash
g++ -O2 -Wall -o /tmp/t cpp/tests/test_capacity.cpp cpp/unified_inventory_rules/capacity.cpp && /tmp/t
```

Consumed by meridian-oss as a git submodule under `third_party/unified-inventory-rules`.

## Layout

```
unified_inventory_rules/        Python package
  capacity.py                   available_capacity / utilization_pct
cpp/unified_inventory_rules/    C++ implementation (capacity.h / capacity.cpp)
tests/                          Python tests
cpp/tests/                      C++ tests
```
