# Load Testing Report

## Catalog browsing 

### Realistic Usage (`browse.js`)

A load test simulating realistic browsing behavior was done by using k6 (as following tests as well). The platform was tested with up to 100 concurrent users over a 12-minute period, which was double the amount of concurrent users that the task required, generating over 77,000 HTTP requests. The system sustained an average throughput of approximately 107 requests per second with a 0% error rate. Response times remained well below performance targets, with 90% of requests completing in under 30 ms and 99% under 50 ms clearing the task requirement easily which was set to 90% of requests within 2 seconds. No noticeable performance degradation was observed at the required load of 50 nor at 100 concurrent users, and system resource utilization did not exceed critical thresholds. The results indicate that the platform comfortably meets all defined performance objectives and has additional capacity for higher traffic volumes.

### Stress Test (`browse-stress.js`)

Since we were far from error thresholds task had, i created a another test in pure purpose to find limits and bottlenecks, in this i removed the sleep timer and made the user curve more aggressive, as a result the primary bottleneck was **Web Server Worker/Socket Limit**, while the total system CPU and memory usages were far below 90% of the system usage, `i/o timeout`'s started popping up aggressively at around 250 concurrent users and 161 TPS (again task requirement target was 10 so this was exceeded easily).

### The Bottleneck: Single-Threaded Execution

Since the server is run using the Django built-in development server (runserver), it only supports serial request processing.

This means the server can only handle one request at a time. During the load test, when one user was waiting for a search result or a book list, the server was effectively 'blocked' for everyone else. Even though the host machine has 6 CPU cores, runserver is incapable of using more than one execution thread. This created a concurrency bottleneck: the i/o timeout errors occurred because requests were piling up in a line faster than the single thread could process them.

**Solution**

Switching from the built-in server to a production-grade WSGI server like Gunicorn allows the platform to utilize Process Parallelism.

By configuring Gunicorn with multiple workers, the application can process multiple requests simultaneously rather than one after another. This transforms the bottleneck from a 'software queue' into a 'hardware limit.'