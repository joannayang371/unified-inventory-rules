# unified-inventory-rules

One implementation of the inventory business rules that meridian-oss and vantage-net currently
implement twice, differently. **Meridian's behaviour is the standard** — this is a drift stop, not a
judgement about which rule is correct. Where the two systems disagreed, meridian wins; the divergent
figure is still reported alongside so nothing is lost while the estate migrates.

```
        before                                  after
  ┌──────────────┐  ┌─────────────┐      ┌──────────────┐  ┌─────────────┐
  │ meridian-oss │  │ vantage-net │      │ meridian-oss │  │ vantage-net │
  │  capacity.cpp│  │ capacity.py │      │   client     │  │   client    │
  │  status.cpp  │  │ models.py   │      └───────┬──────┘  └──────┬──────┘
  │  circuit_    │  │ circuits.py │              │  HTTP :8090    │
  │   counter.cpp│  │             │              └───────┬────────┘
  └──────┬───────┘  └──────┬──────┘                      v
         │                 │                  ┌─────────────────────────┐
      answer A          answer B              │ unified-inventory-rules │
         └──── disagree ───┘                  │  capacity / lifecycle   │
                                              │  / circuits             │
                                              └───────────┬─────────────┘
                                                     one answer
```

## The three canonical rules

### 1. Capacity — `unified_rules/capacity.py`

```
available = max(total - allocated, 0)          utilization = allocated * 100 / total  (integer)
```

The maintenance buffer is **not** withheld (meridian `mediation/capacity.cpp`; vantage
`app/inventory/capacity.py` subtracted it). Callers may still pass
`maintenance_buffer_mbps`: it is echoed back and reported as
`available_mbps_if_buffer_withheld`, but it never changes `available_mbps`.

```
                total_capacity
 |<--------------------------------------------->|
 |   allocated        | buffer |    spare        |
 |<------------------>|<------>|<--------------->|
 canonical available  ============================>
 (vantage's old rule)          ==================>   reported, not applied
```

On the shared seed data this moves vantage from 12 to 15 serviceable locations for a 350 Mbps quote,
and total advertised availability from 13,440 to 18,190 Mbps.

### 2. Lifecycle status — `unified_rules/lifecycle.py`

Three canonical codes, and ACTIVE **and** PLANNED count as inventory
(meridian `mediation/status.cpp::status_is_countable`).

```
  1 ACTIVE          <- vantage ACTIVE
  2 PLANNED         <- vantage PLANNED, RESERVED     (lossy)
  3 DECOMMISSIONED  <- vantage RETIRED, MAINTENANCE  (lossy)
```

`RESERVED` and `MAINTENANCE` have no canonical equivalent, so every normalisation returns
`source`, `lossy` and a `note` rather than quietly collapsing them. This matters: meridian field
practice overloads code 3 for temporarily-down assets, so a `MAINTENANCE` site normalises to
DECOMMISSIONED and drops out of countable inventory while it is still live. The flag makes those
records (6 in the vantage seed set) reviewable instead of invisible.

### 3. Active circuits — `unified_rules/circuits.py`

A circuit is active when its **status** is ACTIVE. Role is not part of the test — "a standby circuit
is still a circuit we own" (meridian `mediation/circuit_counter.cpp`). vantage counted PRIMARY only.

```
meridian seed  226 active / 686,000 Mbps   (PRIMARY 149, STANDBY 36, FAILOVER 41)
vantage  seed   57 active                  (PRIMARY  35, STANDBY 10, FAILOVER 12)
                ^ was 35 under vantage's PRIMARY-only rule
```

The roll-up also returns `redundant_count` / `redundant_capacity_mbps`, so a consumer that needs the
PRIMARY-only figure subtracts it instead of re-implementing a second rule.

## Service

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn unified_rules.api:app --port 8090
```

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | liveness + ruleset version |
| `GET /v1/rules` | rule manifest: the canonical definition, the meridian source file and the vantage divergence for each rule |
| `POST /v1/capacity/available` | `{total_mbps, allocated_mbps, maintenance_buffer_mbps?, requested_mbps?}` |
| `POST /v1/capacity/sites` | batch site/location availability, `requested_mbps` filter |
| `POST /v1/lifecycle/normalize` | normalise a list of statuses in either dialect |
| `POST /v1/circuits/rollup` | active count, active capacity, per-role breakdown |

Requests carry each caller's own field names; `unified_rules/dialects.py` maps
`meridian` (`STATUS_CD`, `CAP_MBPS`, `TOTAL_CAP_MBPS`, …) and `vantage`
(`lifecycle_state`, `capacity_mbps`, `total_capacity_mbps`, …) onto the canonical inputs, and
auto-detects the dialect when it is not stated. The service owns rules, not schemas: neither repo
has to rename a column to adopt it.

```bash
curl -s localhost:8090/v1/capacity/available \
  -d '{"total_mbps":1000,"allocated_mbps":600,"maintenance_buffer_mbps":150,"requested_mbps":350}' \
  -H 'Content-Type: application/json'
# {"available_mbps":400, ... "available_mbps_if_buffer_withheld":250,"can_support":true}
```

## Clients

- `clients/python/unified_rules_client.py` — stdlib-only, for vantage-net (adds no dependency).
- `clients/cpp/unified_rules_client.{h,cpp}` — curl-backed, for meridian-oss (adds no HTTP/JSON
  library). Build with `g++ -c clients/cpp/unified_rules_client.cpp`.

## Adoption

The intent is that the six call sites below become thin wrappers, not that they keep a local copy:

| repo | replace | with |
| --- | --- | --- |
| meridian-oss | `mediation/capacity.cpp::available_capacity` | `UnifiedRules::available_capacity` |
| meridian-oss | `mediation/status.cpp::status_label/status_is_countable` | `UnifiedRules::normalize_status` |
| meridian-oss | `mediation/circuit_counter.cpp` | `POST /v1/circuits/rollup` |
| vantage-net | `app/inventory/capacity.py::available_capacity` | `UnifiedRules.capacity()` |
| vantage-net | `app/inventory/locations.py::enrich_location` | `UnifiedRules.sites()` |
| vantage-net | `app/inventory/circuits.py::is_active` | `UnifiedRules.circuit_rollup()` |

Rating, tax/discount ordering and management addressing are **not** in this service. Those
divergences are live business questions (a 22.7% revenue swing, a differing taxable base, and six
colliding management addresses); freezing either behaviour as canonical would be the wrong call to
make in code.

## Tests

```bash
pytest        # 38 tests
ruff check .
```

`tests/fixtures/` vendors the seed data from both repos, so every rule is asserted against real
meridian and vantage records — including "Downtown Fiber Ring" and location `RIV-01`, which exist in
both systems and now roll up identically.
