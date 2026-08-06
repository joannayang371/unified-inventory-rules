#ifndef UNIFIED_INVENTORY_RULES_CAPACITY_H
#define UNIFIED_INVENTORY_RULES_CAPACITY_H

/* Canonical available-capacity math shared by meridian-oss and vantage-net.

   available = total - allocated - maintenance_buffer   (never negative)

   Keep this in lockstep with the Python implementation in
   unified_inventory_rules/capacity.py. */

namespace unified_inventory_rules {

int available_capacity(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

double utilization_pct(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

}  // namespace unified_inventory_rules

#endif
