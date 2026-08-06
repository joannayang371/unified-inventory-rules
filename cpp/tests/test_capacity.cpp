#include <cassert>
#include <cmath>
#include <cstdio>

#include "inventory_rules/capacity.h"

using namespace inventory_rules;

int main() {
  // Vantage standard, RIV-01: 1000 - 600 - 150
  assert(available_capacity(1000, 600, 150) == 250);
  // no buffer reduces to total - allocated
  assert(available_capacity(1000, 600) == 400);
  // never negative
  assert(available_capacity(100, 90, 50) == 0);
  // utilization includes the buffer
  assert(std::fabs(utilization_pct(1000, 600, 150) - 75.0) < 1e-9);
  // zero total
  assert(utilization_pct(0, 0, 0) == 0.0);

  printf("all C++ capacity tests passed\n");
  return 0;
}
