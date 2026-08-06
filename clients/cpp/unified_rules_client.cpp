#include "unified_rules_client.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>

static std::string shell_escape(const std::string &s) {
  std::string out = "'";
  for (size_t i = 0; i < s.size(); i++) {
    if (s[i] == '\'') out += "'\\''";
    else out += s[i];
  }
  out += "'";
  return out;
}

UnifiedRules::UnifiedRules() {
  const char *env = getenv("UNIFIED_RULES_URL");
  base_url_ = env ? env : "http://localhost:8090";
}

UnifiedRules::UnifiedRules(const std::string &base_url) : base_url_(base_url) {}

std::string UnifiedRules::post(const std::string &path, const std::string &json_body) {
  std::string cmd = "curl -sS -X POST -H 'Content-Type: application/json' -d ";
  cmd += shell_escape(json_body);
  cmd += " ";
  cmd += shell_escape(base_url_ + path);
  FILE *pipe = popen(cmd.c_str(), "r");
  if (!pipe) return "";
  std::string out;
  char buf[512];
  while (fgets(buf, sizeof(buf), pipe)) out += buf;
  if (pclose(pipe) != 0) return "";
  return out;
}

/* the responses are flat objects of integers, so a key scan is enough here and
   keeps meridian free of a JSON dependency. */
long UnifiedRules::extract_long(const std::string &body, const std::string &key) {
  std::string needle = "\"" + key + "\":";
  size_t at = body.find(needle);
  if (at == std::string::npos) return -1;
  return atol(body.c_str() + at + needle.size());
}

long UnifiedRules::available_capacity(long total_mbps, long allocated_mbps) {
  char body[256];
  snprintf(body, sizeof(body),
           "{\"total_mbps\":%ld,\"allocated_mbps\":%ld}", total_mbps, allocated_mbps);
  std::string res = post("/v1/capacity/available", body);
  if (res.empty()) return -1;
  return extract_long(res, "available_mbps");
}

int UnifiedRules::normalize_status(const std::string &status) {
  std::string body = "{\"statuses\":[\"" + status + "\"]}";
  std::string res = post("/v1/lifecycle/normalize", body);
  if (res.empty()) return -1;
  return (int)extract_long(res, "code");
}
