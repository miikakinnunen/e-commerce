## Load Testing Report

All load testing files are located at `/backend/load-tests/`, all the tests were performed using k6. Total of six different scenarios are included, three different usage scenarios and each of them have two separate load scenarios, one that aims for more realistic load and another to stress the limits.

### Catalog browsing (`browse.js`)

A load test simulating realistic browsing behavior was done by using k6 (as following tests as well). The platform was tested with up to 100 concurrent users over a 12-minute period, which was double the amount of concurrent users that the task required, generating over 77,000 HTTP requests. The system sustained an average throughput of approximately 107 requests per second with a 0% error rate. Response times remained well below performance targets, with 90% of requests completing in under 30 ms and 99% under 50 ms clearing the task requirement easily which was set to 90% of requests within 2 seconds. No noticeable performance degradation was observed at the required load of 50 nor at 100 concurrent users, and system resource utilization did not exceed critical thresholds. The results indicate that the platform comfortably meets all defined performance objectives and has additional capacity for higher traffic volumes. At approximately 50 concurrent users, the application process reached ~90% utilization of a single CPU core. Total system CPU utilization remained well below 90%.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 29.31ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 100+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 107 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~50-55 requests/sec
    * Peak sustained load (~100 users): ~107 requests/sec


### Stress Test (`browse-stress.js`)

Since we were far from error thresholds task had, i created a another test in pure purpose to find limits and bottlenecks, in this i removed the sleep timer and made the user curve more aggressive, as a result the primary bottleneck was **Web Server Worker/Socket Limit**, while the total system CPU and memory usages were far below 90% of the system usage, `i/o timeout`'s started popping up aggressively at around 250 concurrent users and 161 TPS (again task requirement target was 10 so this was exceeded easily).

### The Bottleneck: Connection and Worker Concurrency

During the stress test, request failures (dial: i/o timeout) began occurring at approximately 250 concurrent users, even though total system CPU and memory utilization remained well below 90%.

This indicates that the primary bottleneck is connection concurrency at the web server layer, not raw CPU or memory capacity. When the number of simultaneous incoming connections exceeded what the server could accept and process concurrently, new connections were unable to be established and timed out.

This behavior is typical when using a development-oriented server configuration or a limited worker/backlog setup, where the number of simultaneous request handlers is constrained.

**Solution**

Switching from the built-in server to a production-grade WSGI server like Gunicorn allows the platform to utilize Process Parallelism.

By configuring Gunicorn with multiple workers, the application can process multiple requests simultaneously rather than one after another. This transforms the bottleneck from a 'software queue' into a 'hardware limit.'


### Auth Flow (`auth.js`)

Next i decided to create a load test for basic authflow, this means `registration`, `login` and `logout`, i used sleep time of 2-4 seconds between user transactions to simulate somewhat realistic usage. In the test users were ramped up to required 50 in the period of 2 minutes, then ramped up even higher to 75 in period of 1 minute and finally ramped down. Total duration of the test was 3.5minutes and during that time 3093 http requests were done with TPS of 14 of the required 10 with the error rate of 0%. Response times for the 90% of the user requests were just above 200ms from the required 2 seconds, while this test was obviously heavier for the CPU, during this test total CPU system usage peaked somewhere around 60%.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 206ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 75+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 14 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~10 requests/sec
    * Peak sustained load (~75 users): ~14 requests/sec


### Stress Test (`auth-stress.js`)

Since limits were not found in the realistic test which went even higher than the required 50 users, i created stress test for this as well. In this test i increased the number of users to 400 within the period of 5 minutes, total system CPU usage exceeded 90% around 120 concurrent users while still staying well below the required 2 seconds of p(90) response times. Bottleneck for this test ended up being the same as for the `browse` test, around at 360 concurrent users I/O errors started appearing, maximum response times for the stress test ended up being 802mx with p(90) of 494ms.


### Cart Functionalities (`cart.js`)

In this test, i simulated user usage where users first navigate to book detail pages, add the book to cart and then followed up with following scenarios:

* 40% chance to add another book into the cart
    * if another book is added, 50% chance to remove the previous book from the cart
* 30% chance to increase the quantity of the initial book
* finally navigating to cart page and fetching book suggestions for the user from the backend

Sleep time of 2-4seconds were used between individual user interractions where it makes realistically sense.

Test lasted 2 minutes and scaled to 100 users during that time, total of 3668 http_requests were made to the backend with 28 TPS and error rate of 0%, avg response time was 20ms and p(90) was under 26ms. No meaningfull CPU or memory load was noted during the test.

**Summary**

* Reponse Time
    * Requirement: 90% < 2s
    * Result: 26ms
* Concurrent Users
    * Requirement: 50 users
    * Result: 100+ users
* Min Throughput
    * Requirement: 10 TPS
    * Result: 28 TPS
* Success Rate
    * Requirement: 98%+
    * Result: 100%
* Expected Throughput
    * Normal load (~50 users): ~28 requests/sec
    * Peak sustained load (~100 users): ~60 requests/sec

### Stress Test (`cart-stress.js`)

For the stress test, i ramped up users by 100 per minute, similarly to previous stress tests the bottleneck ended up I/O errors that started occuring around 490 concurrent users, CPU and Memory loads were good at this stage with overall system CPU load around 30-40% and application CPU load around 2 threads. 

From the tests performed, registering and logging in are by the far most CPU heavy tasks.