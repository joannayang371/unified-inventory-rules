#include "inventory_rules/capacity.h"

#include <cmath>

namespace inventory_rules {

int available_capacity(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps) {
  int avail = total_mbps - allocated_mbps - maintenance_buffer_mbps;
  if (avail < 0) avail = 0;
  return avail;
}

double utilization_pct(int total_mbps, int allocated_mbps,
                       int maintenance_buffer_mbps) {
  if (total_mbps <= 0) return 0.0;
  double pct = (allocated_mbps + maintenance_buffer_mbps) * 100.0 / total_mbps;
  return std::round(pct * 100.0) / 100.0;
}

}  // namespace inventory_rules
