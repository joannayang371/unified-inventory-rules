#include "inventory_rules/capacity.h"

#include <cassert>
#include <cmath>
#include <cstdio>

int main() {
  using namespace inventory_rules;

  // RIV-01: the canonical example. 1000 - 600 - 150 = 250.
  assert(available_capacity(1000, 600, 150) == 250);
  // Default buffer of 0 gives plain total - allocated.
  assert(available_capacity(1000, 600) == 400);
  // Never negative.
  assert(available_capacity(100, 90, 50) == 0);
  // Utilization includes the buffer.
  assert(std::fabs(utilization_pct(1000, 600, 150) - 75.0) < 1e-9);
  assert(std::fabs(utilization_pct(0, 0, 0)) < 1e-9);
  // 101/800 = 12.625 rounds half away from zero to 12.63, matching Python.
  assert(std::fabs(utilization_pct(800, 101) - 12.63) < 1e-9);

  printf("all C++ capacity tests passed\n");
  return 0;
}
