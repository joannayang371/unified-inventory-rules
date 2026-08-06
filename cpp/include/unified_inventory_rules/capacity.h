#ifndef UNIFIED_INVENTORY_RULES_CAPACITY_H
#define UNIFIED_INVENTORY_RULES_CAPACITY_H

/* canonical available-capacity rule, see spec/capacity.md

   available = total - allocated - maintenance_buffer, floored at zero.
   capacity held back for maintenance windows is not sellable, so it is
   withheld before quoting and counted as consumed for utilization. */

namespace unified_inventory_rules {

const char *const AVAILABILITY_RULE =
    "available = total_capacity - allocated - maintenance_buffer";

/* mbps still sellable at a location */
int available_capacity(int total_mbps, int allocated_mbps, int maintenance_buffer_mbps = 0);

/* share of total capacity that is spoken for, buffer included, 2 decimal places */
double utilization_pct(int total_mbps, int allocated_mbps, int maintenance_buffer_mbps = 0);

/* whether the requested bandwidth can be sold at this location today */
bool can_support(int total_mbps, int allocated_mbps, int maintenance_buffer_mbps,
                 int requested_mbps);

}  // namespace unified_inventory_rules

#endif
