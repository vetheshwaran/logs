There is an access log at /app/access.log. Parse it and write a JSON summary report
to /app/report.json with exactly these keys:

- "total_requests": integer, total number of log lines (requests)
- "unique_ips": integer, number of distinct client IP addresses
- "top_path": string, the request path that appears most often

Example: {"total_requests": 6, "unique_ips": 3, "top_path": "/index.html"}
