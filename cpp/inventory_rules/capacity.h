#ifndef INVENTORY_RULES_CAPACITY_H
#define INVENTORY_RULES_CAPACITY_H

/* Canonical available-capacity math shared by meridian-oss and vantage-net.

   available = total - allocated - maintenance_buffer

   A link reserved for maintenance is not spare capacity, so the maintenance
   buffer is withheld on top of what is already allocated. Callers with no
   maintenance buffer (e.g. per-circuit roll-ups) leave it at the default 0,
   which reduces to total - allocated. */

namespace inventory_rules {

int available_capacity(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

double utilization_pct(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

}  // namespace inventory_rules

#endif
