/* runs the shared conformance suite in spec/capacity_cases.csv against the C++
   implementation, so the C++ and Python ports cannot drift. */

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "unified_inventory_rules/capacity.h"

namespace {

std::vector<std::string> split_line(const std::string &line) {
  std::vector<std::string> out;
  std::string cur;
  for (size_t i = 0; i < line.size(); i++) {
    if (line[i] == ',') {
      out.push_back(cur);
      cur.clear();
      continue;
    }
    cur += line[i];
  }
  out.push_back(cur);
  return out;
}

}  // namespace

int main(int argc, char **argv) {
  std::string path = argc > 1 ? argv[1] : "spec/capacity_cases.csv";
  std::ifstream f(path.c_str());
  if (!f.good()) {
    fprintf(stderr, "cannot read %s\n", path.c_str());
    return 1;
  }

  std::string line;
  std::getline(f, line);
  std::vector<std::string> hdr = split_line(line);

  int failures = 0;
  int checked = 0;
  while (std::getline(f, line)) {
    if (line.empty()) continue;
    std::vector<std::string> v = split_line(line);
    std::map<std::string, std::string> r;
    for (size_t i = 0; i < hdr.size() && i < v.size(); i++) r[hdr[i]] = v[i];

    int total = atoi(r["total_mbps"].c_str());
    int allocated = atoi(r["allocated_mbps"].c_str());
    int buffer_mbps = atoi(r["maintenance_buffer_mbps"].c_str());
    int requested = atoi(r["requested_mbps"].c_str());

    int avail = unified_inventory_rules::available_capacity(total, allocated, buffer_mbps);
    double util = unified_inventory_rules::utilization_pct(total, allocated, buffer_mbps);
    bool supported =
        unified_inventory_rules::can_support(total, allocated, buffer_mbps, requested);

    int want_avail = atoi(r["expect_available_mbps"].c_str());
    double want_util = atof(r["expect_utilization_pct"].c_str());
    bool want_supported = r["expect_can_support"] == "1";

    checked++;
    if (avail != want_avail || std::fabs(util - want_util) > 0.0001 ||
        supported != want_supported) {
      failures++;
      fprintf(stderr, "FAIL %s: available %d (want %d), utilization %.2f (want %.2f), "
                      "can_support %d (want %d)\n",
              r["case_id"].c_str(), avail, want_avail, util, want_util,
              supported ? 1 : 0, want_supported ? 1 : 0);
    }
  }

  if (checked == 0) {
    fprintf(stderr, "no conformance cases found in %s\n", path.c_str());
    return 1;
  }
  printf("%d conformance cases, %d failures\n", checked, failures);
  return failures == 0 ? 0 : 1;
}
