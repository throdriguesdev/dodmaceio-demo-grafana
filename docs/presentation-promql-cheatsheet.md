# DevOps Days Presentation - PromQL Query Cheatsheet

**For: Observability-Driven FinOps: Reducing Cloud Costs with Grafana + LGTM Stack**

---

## 🎯 Key Concepts & Queries Used in Demo

### 1. Utilization vs. Allocation (Over-Provisioning Detection)

**Concept:** Compare what you *allocated* (CPU requests/limits) vs. what you *actually use*.

#### Query: CPU Utilization Percentage
```promql
(
  rate(container_cpu_usage_seconds_total{container!=""}[5m])
  /
  on(namespace, pod, container) group_left()
  kube_pod_container_resource_requests{resource="cpu", unit="core"}
) * 100
```

**What it shows:** % of allocated CPU actually being used
**Expected result:** Production services should be 40-80%. Below 30% = over-provisioned.

---

#### Query: Over-Provisioned Pod Count
```promql
count(
  (
    rate(container_cpu_usage_seconds_total{container!=""}[5m])
    /
    on(namespace, pod, container) group_left()
    kube_pod_container_resource_requests{resource="cpu", unit="core"}
  ) < 0.3
)
```

**What it shows:** Number of pods using < 30% of allocated CPU
**Talking Point:** "We have X pods that are over-provisioned by 70%+"

---

### 2. Percentile Analysis (P95 for Peak Normal Load)

**Concept:** Don't rightsize based on average. Use P95 to capture peak load while ignoring outliers.

#### Query: P95 CPU Usage Over 24 Hours
```promql
quantile_over_time(0.95,
  rate(container_cpu_usage_seconds_total{container!=""}[5m])[24h:1h]
)
```

**What it shows:** The 95th percentile CPU usage (peak normal load)
**Insight:** If P95 = 1.5 cores but allocated = 4 cores → rightsize to ~2 cores (with buffer)

---

### 3. Time Variations (Day/Night, Weekday/Weekend)

**Concept:** Analyze consumption patterns to find idle periods.

#### Query: Staging Environment CPU Pattern (After-Hours Detection)
```promql
avg(
  rate(container_cpu_usage_seconds_total{container!="", environment="staging"}[5m])
) by (pod)
```

**Dashboard View:** Time-series graph over 24 hours
**Expected Pattern:** High during business hours (9 AM - 5 PM), drops to near-zero after 7 PM

**Talking Point:**
> "Look at this drop after 7 PM. Our staging environment goes from 0.5 cores to 0.02 cores. This is wasted money. We should implement scheduled shutdown."

---

#### Query: Weekend Idle Detection
```promql
avg_over_time(
  rate(container_cpu_usage_seconds_total{environment="development"}[5m])[2d:1h]
)
```

**Time Range:** Set to weekend (Saturday-Sunday)
**Insight:** Development pods should be near-zero on weekends

---

### 4. The Idle Instance Search

**Concept:** Flag any resource with P95 < 5% over 7 days = instant money back.

#### Query: Idle Pods (Consistently Low Usage)
```promql
count(
  avg_over_time(
    container_cpu_usage_seconds_total{container!=""}[30m]
  ) < 0.1
)
```

**What it shows:** Pods using < 0.1 cores consistently
**Action:** Decommission or scale down

---

#### Query: Idle Pods by Environment
```promql
sum by (environment) (
  rate(container_cpu_usage_seconds_total{container!=""}[5m]) < 0.05
)
```

**Dashboard:** Bar chart showing idle count per environment
**Expected:** Non-production should have higher idle counts

---

### 5. Cloud Cost Tracking (The Money View)

**Concept:** Translate resource usage into actual dollar costs.

#### Query: Total Monthly Cost
```promql
sum(cloud_cost_total_monthly_usd)
```

**What it shows:** Total estimated monthly cloud spend
**Demo Value:** ~$3,800/month

---

#### Query: Cost by Environment
```promql
sum(cloud_cost_monthly_usd) by (environment)
```

**Dashboard:** Time-series showing production vs. staging vs. dev costs
**Talking Point:**
> "Production is 60-70% of costs, but staging + dev combined is 30-40%. That's $1,200/month for non-production environments that are idle 50% of the time."

---

#### Query: Cost by Cloud Service
```promql
sum(cloud_cost_monthly_usd) by (cloud_service)
```

**What it shows:** RDS, EC2, EKS, S3, Lambda costs breakdown
**Insight:** Identify top 3 cost centers to prioritize optimization

---

### 6. Unit Economics (Cost per Transaction)

**Concept:** Calculate how much each business transaction costs in infrastructure.

#### Query: CPU Seconds per 1000 Requests
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
  /
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
) * 1000
```

**What it shows:** CPU seconds consumed per 1000 successful requests
**Expected Values:**
- Efficient service (payment-api): ~2-5 CPU-seconds per 1K requests
- Inefficient service (legacy-monolith): ~50+ CPU-seconds per 1K requests

**Talking Point:**
> "Both services handle requests, but the legacy monolith uses 25x more CPU per transaction. This is our #1 optimization target."

---

### 7. Wasted Resources (Total Opportunity)

#### Query: Total Wasted CPU Cores
```promql
sum(kube_pod_container_resource_requests{resource="cpu", unit="core"})
-
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m]))
```

**What it shows:** Total allocated but unused CPU cores
**Demo Value:** ~20-25 cores wasted

**Cost Calculation:**
If 1 CPU core = $30/month (EKS pricing), then 25 cores = $750/month waste

---

#### Query: Total Wasted Memory (GB)
```promql
(
  sum(kube_pod_container_resource_requests{resource="memory", unit="byte"})
  -
  sum(container_memory_working_set_bytes{container!=""})
) / 1024 / 1024 / 1024
```

**What it shows:** Total allocated but unused memory in GB

---

## 🎤 Presentation Flow - Query Mapping

### Slide 8-12: Step 2: Identifying Waste

**Show Dashboard:** Resource Utilization & Rightsizing
**Key Query:** Over-provisioned pod count + CPU utilization %
**Talking Point:**
> "We have 12 over-provisioned pods using less than 30% of their CPU. Let's look at the top offenders..."

**Drill Down Query:**
```promql
sort_desc(
  (
    rate(container_cpu_usage_seconds_total{container!=""}[5m])
    / on(namespace, pod, container)
    kube_pod_container_resource_requests{resource="cpu"}
  ) * 100
)
```

---

### Slide 12-15: Step 3: Understanding Value vs. Cost

**Show Dashboard:** Unit Economics
**Key Query:** CPU seconds per 1000 requests
**Talking Point:**
> "Now let's see which services are efficient vs. wasteful. Unit economics tells us the cost of delivering value..."

**Show Table:** Services ranked by efficiency

---

### Slide 15-17: Case Study: Finding Idle Instances

**Show Dashboard:** Idle Resources Detection
**Key Queries:**
1. After-hours idle pod count
2. Staging CPU usage pattern (time-series)
3. Weekend idle pods

**Actionable Insight:**
> "Every evening at 7 PM, our staging environment drops to 5% utilization but we're paying 100%. Scheduled shutdown = $200/month saved."

---

## 💡 Actionable Recommendations (With Queries)

### 1. Scheduled Shutdown for Non-Prod

**Query to Identify Candidates:**
```promql
# Pods idle after 7 PM
count(
  container_cpu_usage_seconds_total{
    container!="",
    environment=~"staging|development"
  }
)
```

**Savings Estimate:** 50% of non-production costs = ~$600/month

---

### 2. Rightsizing Over-Provisioned Pods

**Query:**
```promql
# Pods using < 20% CPU
topk(10,
  (rate(container_cpu_usage_seconds_total{container!=""}[5m])
   / on(namespace, pod, container)
   kube_pod_container_resource_requests{resource="cpu"}) * 100
)
```

**Action:** Reduce CPU requests by 50% for identified pods
**Savings Estimate:** ~$450/month

---

### 3. Lambda Optimization (Fastest Growing Cost)

**Query:**
```promql
# Lambda cost growth rate
(
  cloud_cost_monthly_usd{cloud_service="lambda"}
  -
  cloud_cost_monthly_usd{cloud_service="lambda"} offset 30d
) / cloud_cost_monthly_usd{cloud_service="lambda"} offset 30d * 100
```

**Expected:** 15% monthly growth
**Action:** Optimize function duration and memory allocation

---

## 🔑 Key Takeaways for Slides

### Slide 18-20: Summary

**Three Queries Every Engineer Should Know:**

1. **Am I over-provisioned?**
   ```promql
   rate(container_cpu_usage_seconds_total[5m])
   / kube_pod_container_resource_requests{resource="cpu"}
   ```

2. **What's idle and can be shut down?**
   ```promql
   avg_over_time(container_cpu_usage_seconds_total[30m]) < 0.1
   ```

3. **How much am I actually spending?**
   ```promql
   sum(cloud_cost_total_monthly_usd) by (environment)
   ```

---

## 📊 Dashboard Links (For Live Demo)

- **Executive Overview:** http://localhost:3000/d/finops-overview
- **Cloud Costs:** http://localhost:3000/d/finops-cloud-costs
- **Rightsizing:** http://localhost:3000/d/finops-rightsizing
- **Idle Resources:** http://localhost:3000/d/finops-idle-resources
- **Unit Economics:** http://localhost:3000/d/finops-unit-economics

---

## 🎯 Final Talking Points

### The FinOps Feedback Loop

**Data → Insight → Action → Savings**

1. **Data:** LGTM Stack (Mimir/Prometheus) collects metrics
2. **Insight:** Grafana dashboards + PromQL reveal patterns
3. **Action:** Rightsize, schedule shutdowns, optimize code
4. **Savings:** $31,200/year (in this demo)

### Start Small

"You don't need to implement everything at once. Start with one query:

```promql
sum(cloud_cost_total_monthly_usd)
```

Then ask: *Where is this money going?* Follow the data."

---

**Demo Environment Details:**
- 14 services across 3 environments
- $3,800/month total spend
- 25+ cores over-provisioned
- Potential savings: $2,600/month = $31,200/year

🚀 **Data is power. FinOps is everyone's job. Start observing your costs today!**
