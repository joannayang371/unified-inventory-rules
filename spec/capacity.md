# Available capacity

Canonical rule for how much bandwidth is still sellable at a customer location.

```
available = max(total - allocated - maintenance_buffer, 0)
utilization_pct = round((allocated + maintenance_buffer) * 100 / total, 2)   # 0 when total <= 0
can_support(requested) = available >= requested
```

The **maintenance buffer** is capacity reserved for planned work and failover headroom. It is
never offered to customers, so it is withheld before quoting and counted as consumed for
utilization. This is the rule vantage-net has always used; meridian-oss previously reported
`total - allocated`, which overstated sellable capacity by the size of the buffer.

A location with no reserved capacity passes `maintenance_buffer = 0` and gets the old
`total - allocated` result, so callers that genuinely have no buffer are unaffected.

`spec/capacity_cases.csv` is the conformance suite. Every implementation in this repo is tested
against it, so the Python and C++ ports cannot drift.

| Column | Meaning |
| --- | --- |
| `case_id` | identifier, unique |
| `total_mbps` / `allocated_mbps` / `maintenance_buffer_mbps` | inputs |
| `requested_mbps` | bandwidth being quoted |
| `expect_available_mbps` / `expect_utilization_pct` / `expect_can_support` | expected outputs |
