done = function(summary, latency, requests)
  local e = summary.errors
  local success = summary.requests - e.status   -- loại HTTP errors khỏi throughput
  io.write(string.format("CSV,%.3f,%.2f,%.2f,%.2f,%.2f,%d,%d,%d,%d\n",
    success / (summary.duration / 1e6),
    latency.mean / 1000,
    latency:percentile(50) / 1000, latency:percentile(95) / 1000, latency:percentile(99) / 1000,
    summary.requests, success, e.status,
    e.connect + e.read + e.write + e.timeout))
end
