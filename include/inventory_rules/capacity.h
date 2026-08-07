#ifndef INVENTORY_RULES_CAPACITY_H
#define INVENTORY_RULES_CAPACITY_H

/* Canonical available-capacity math, shared by meridian-oss and vantage-net.

   Vantage's rule is the standard: the maintenance buffer is capacity reserved
   for planned work and failover headroom, so it is withheld before anything is
   quoted.

       available = total - allocated - maintenance_buffer

   maintenance_buffer_mbps defaults to 0 so callers that do not track a buffer
   get plain total - allocated. */

namespace inventory_rules {

int available_capacity(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

double utilization_pct(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps = 0);

}  // namespace inventory_rules

#endif
