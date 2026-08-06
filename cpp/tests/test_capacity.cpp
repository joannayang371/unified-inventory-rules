#include <cassert>
#include <cstdio>
#include "../unified_inventory_rules/capacity.h"

using namespace unified_inventory_rules;

int main() {
  assert(available_capacity(1000, 600, 150) == 250);
  assert(available_capacity(1000, 600) == 400);
  assert(available_capacity(100, 90, 50) == 0);
  assert(utilization_pct(1000, 600, 150) == 75.0);
  assert(utilization_pct(0, 0, 0) == 0.0);
  printf("cpp capacity tests passed\n");
  return 0;
}
