/* Minimal client for meridian-oss.

   meridian links no HTTP or JSON library, so this header keeps the surface
   deliberately small: it shells out to curl, posts a body the caller builds,
   and returns the raw response for the caller to scan. The intent is that
   mediation/capacity.cpp, mediation/status.cpp and mediation/circuit_counter.cpp
   become thin wrappers over these calls rather than second implementations.

   Usage:

     UnifiedRules rules;                     // UNIFIED_RULES_URL or :8090
     long avail = rules.available_capacity(1000, 600);
     int  code  = rules.normalize_status("MAINTENANCE");

   Build: g++ -c clients/cpp/unified_rules_client.cpp
*/

#ifndef UNIFIED_RULES_CLIENT_H
#define UNIFIED_RULES_CLIENT_H

#include <string>

class UnifiedRules {
 public:
  UnifiedRules();
  explicit UnifiedRules(const std::string &base_url);

  /* available = total - allocated, per the canonical ruleset. returns -1 on
     transport failure so the caller can fail loudly instead of billing zero. */
  long available_capacity(long total_mbps, long allocated_mbps);

  /* canonical status code (1 ACTIVE, 2 PLANNED, 3 DECOMMISSIONED), -1 on failure */
  int normalize_status(const std::string &status);

  /* raw POST, for callers that need the full roll-up document */
  std::string post(const std::string &path, const std::string &json_body);

 private:
  std::string base_url_;
  long extract_long(const std::string &body, const std::string &key);
};

#endif
