/* Golden-vector runner for the C++ implementation.

   Reads vectors/capacity_vectors.json and asserts the C++ functions reproduce
   every expected value. The Python test suite reads the same file, so the two
   implementations are provably in sync.

   Utilization in C++ is integer arithmetic, so the runner compares against
   "utilization_pct_int" (the truncated form of "utilization_pct"). */

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

#include "capacity.h"

namespace {

struct Vector {
  std::string name;
  int total;
  int allocated;
  int buffer;
  int available;
  int utilization;
};

std::string read_file(const std::string &path) {
  std::ifstream in(path.c_str());
  std::stringstream ss;
  ss << in.rdbuf();
  return ss.str();
}

/* Minimal extractor: finds "key": <number> after position from. */
bool number_after(const std::string &text, const std::string &key, size_t from, size_t limit, int *out) {
  std::string needle = "\"" + key + "\"";
  size_t at = text.find(needle, from);
  if (at == std::string::npos || at >= limit) return false;
  at = text.find(':', at);
  if (at == std::string::npos) return false;
  at++;
  while (at < text.size() && (text[at] == ' ' || text[at] == '\t')) at++;
  *out = atoi(text.c_str() + at);
  return true;
}

bool string_after(const std::string &text, const std::string &key, size_t from, size_t limit, std::string *out) {
  std::string needle = "\"" + key + "\"";
  size_t at = text.find(needle, from);
  if (at == std::string::npos || at >= limit) return false;
  at = text.find('"', text.find(':', at));
  if (at == std::string::npos) return false;
  size_t end = text.find('"', at + 1);
  *out = text.substr(at + 1, end - at - 1);
  return true;
}

std::vector<Vector> load_vectors(const std::string &path) {
  std::string text = read_file(path);
  std::vector<Vector> out;
  size_t array_at = text.find("\"vectors\"");
  if (array_at == std::string::npos) return out;
  size_t cursor = text.find('[', array_at);
  while (true) {
    size_t open = text.find('{', cursor);
    if (open == std::string::npos) break;
    size_t close = text.find('}', open);
    if (close == std::string::npos) break;
    Vector v;
    if (number_after(text, "total", open, close, &v.total) &&
        number_after(text, "allocated", open, close, &v.allocated) &&
        number_after(text, "buffer", open, close, &v.buffer) &&
        number_after(text, "available_mbps", open, close, &v.available) &&
        number_after(text, "utilization_pct_int", open, close, &v.utilization)) {
      string_after(text, "name", open, close, &v.name);
      out.push_back(v);
    }
    cursor = close + 1;
  }
  return out;
}

}  // namespace

int main(int argc, char **argv) {
  std::string path = argc > 1 ? argv[1] : "vectors/capacity_vectors.json";
  std::vector<Vector> vectors = load_vectors(path);
  if (vectors.empty()) {
    fprintf(stderr, "no vectors loaded from %s\n", path.c_str());
    return 1;
  }
  int failures = 0;
  for (size_t i = 0; i < vectors.size(); i++) {
    Vector v = vectors[i];
    int available = available_capacity(v.total, v.allocated, v.buffer);
    int utilization = utilization_pct(v.total, v.allocated, v.buffer);
    bool ok = available == v.available && utilization == v.utilization;
    if (!ok) {
      failures++;
      printf("FAIL %-44s available %d (want %d) utilization %d (want %d)\n",
             v.name.c_str(), available, v.available, utilization, v.utilization);
    } else {
      printf("ok   %-44s available=%-6d utilization=%d%%\n", v.name.c_str(), available, utilization);
    }
  }
  /* Two-argument call sites must behave exactly as buffer = 0. */
  if (available_capacity(1000, 600) != available_capacity(1000, 600, 0) ||
      utilization_pct(1000, 600) != utilization_pct(1000, 600, 0)) {
    printf("FAIL default buffer argument is not equivalent to 0\n");
    failures++;
  }
  printf("\n%d vectors, %d failures\n", (int)vectors.size(), failures);
  return failures == 0 ? 0 : 1;
}
