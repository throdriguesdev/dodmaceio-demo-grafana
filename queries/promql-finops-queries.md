# FinOps PromQL Queries Collection

This document contains PromQL queries organized by cost optimization scenario for the FinOps presentation.

---

## 1. Resource Utilization & Rightsizing

### CPU Utilization vs Allocation

**Average CPU Utilization by Pod**
```promql
avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod, container)
```

**CPU Requests by Pod**
```promql
sum(kube_pod_container_resource_requests{resource="cpu", unit="core"}) by (namespace, pod, container)
```

**CPU Limits by Pod**
```promql
sum(kube_pod_container_resource_limits{resource="cpu", unit="core"}) by (namespace, pod, container)
```

**CPU Utilization as Percentage of Request**
```promql
(
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod, container)
  /
  sum(kube_pod_container_resource_requests{resource="cpu", unit="core"}) by (namespace, pod, container)
) * 100
```

**P95 CPU Utilization Over 7 Days**
```promql
quantile_over_time(0.95,
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod)[7d:1h]
)
```

### Memory Utilization vs Allocation

**Average Memory Utilization by Pod**
```promql
avg(container_memory_working_set_bytes{container!=""}) by (namespace, pod, container)
```

**Memory Requests by Pod**
```promql
sum(kube_pod_container_resource_requests{resource="memory", unit="byte"}) by (namespace, pod, container)
```

**Memory Utilization as Percentage of Request**
```promql
(
  avg(container_memory_working_set_bytes{container!=""}) by (namespace, pod, container)
  /
  sum(kube_pod_container_resource_requests{resource="memory", unit="byte"}) by (namespace, pod, container)
) * 100
```

**Over-Provisioned Pods (CPU < 20% of Request)**
```promql
(
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod, container)
  /
  sum(kube_pod_container_resource_requests{resource="cpu", unit="core"}) by (namespace, pod, container)
) * 100 < 20
```

---

## 2. Idle Resource Detection

### Low CPU Utilization

**Pods with P95 CPU < 5% Over Last Week**
```promql
quantile_over_time(0.95,
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod)[7d:1h]
) < 0.05
```

**Services with Consistent Low CPU (< 10%)**
```promql
avg_over_time(
  (rate(container_cpu_usage_seconds_total{container!=""}[5m]))[24h:1h]
) by (namespace, pod, service_name) < 0.1
```

### Time-Based Idle Detection

**After-Hours CPU Usage (7 PM - 7 AM)**
```promql
avg(
  rate(container_cpu_usage_seconds_total{container!=""}[5m])
  and hour() >= 19 or hour() < 7
) by (namespace, pod, environment)
```

**Weekend CPU Usage**
```promql
avg(
  rate(container_cpu_usage_seconds_total{container!=""}[5m])
  and day_of_week() > 5
) by (namespace, pod, environment)
```

### Idle Instance Count

**Count of Idle Pods (< 5% CPU for 24h)**
```promql
count(
  avg_over_time(
    rate(container_cpu_usage_seconds_total{container!=""}[5m])[24h:1h]
  ) < 0.05
) by (namespace, environment)
```

---

## 3. Unit Economics & Cost Per Transaction

### Business Metrics

**Request Rate by Service**
```promql
sum(rate(http_requests_total{status=~"2.."}[5m])) by (service_name, namespace)
```

**Successful Transactions per Second**
```promql
sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
```

**Total Requests per Day**
```promql
sum(increase(http_requests_total[24h])) by (service_name, environment)
```

### Resource Cost Proxy

**CPU Seconds per Service**
```promql
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name, namespace)
```

**Memory GB-Hours per Service**
```promql
sum(container_memory_working_set_bytes{container!=""}) by (service_name, namespace) / 1024 / 1024 / 1024
```

### Unit Cost Calculations

**CPU Seconds per 1000 Requests**
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
  /
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
) * 1000
```

**Memory MB per Request**
```promql
(
  sum(container_memory_working_set_bytes{container!=""}) by (service_name)
  /
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
) / 1024 / 1024
```

**Cost Efficiency Score (Requests per CPU Core)**
```promql
sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
/
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
```

### Cost Comparison Between Services

**Service Cost Efficiency Ranking**
```promql
sort_desc(
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
  /
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
)
```

---

## 4. Environment Comparison

### Cost by Environment

**CPU Usage by Environment**
```promql
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (environment)
```

**Memory Usage by Environment**
```promql
sum(container_memory_working_set_bytes{container!=""}) by (environment) / 1024 / 1024 / 1024
```

**Production vs Non-Production Cost Ratio**
```promql
sum(rate(container_cpu_usage_seconds_total{container!="", environment="production"}[5m]))
/
sum(rate(container_cpu_usage_seconds_total{container!="", environment!="production"}[5m]))
```

---

## 5. Waste Detection Queries

### Over-Provisioned Resources

**Total Wasted CPU Cores (Allocated but Unused)**
```promql
sum(
  kube_pod_container_resource_requests{resource="cpu", unit="core"}
  -
  rate(container_cpu_usage_seconds_total{container!=""}[5m])
) by (namespace)
```

**Total Wasted Memory GB**
```promql
sum(
  kube_pod_container_resource_requests{resource="memory", unit="byte"}
  -
  container_memory_working_set_bytes{container!=""}
) by (namespace) / 1024 / 1024 / 1024
```

**Percentage of Wasted Resources**
```promql
(
  sum(kube_pod_container_resource_requests{resource="cpu", unit="core"})
  -
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m]))
)
/
sum(kube_pod_container_resource_requests{resource="cpu", unit="core"})
* 100
```

---

## 6. Trend Analysis

### Week-over-Week Cost Growth

**CPU Usage Growth Rate**
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m]))
  -
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m] offset 7d))
)
/
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m] offset 7d))
* 100
```

**Daily Cost Trend (7-day moving average)**
```promql
avg_over_time(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m]))[7d:1h]
)
```

---

## 7. Alerting Queries

### High-Value Alerts for Cost Optimization

**Alert: Pod Underutilized for 24 Hours**
```promql
avg_over_time(
  (
    rate(container_cpu_usage_seconds_total{container!=""}[5m])
    /
    kube_pod_container_resource_requests{resource="cpu", unit="core"}
  )[24h:1h]
) < 0.20
```

**Alert: Environment Consuming More Than Production**
```promql
sum(rate(container_cpu_usage_seconds_total{container!="", environment="staging"}[5m]))
>
sum(rate(container_cpu_usage_seconds_total{container!="", environment="production"}[5m]))
```

**Alert: Cost Spike (> 30% increase in 1 hour)**
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m]))
  -
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m] offset 1h))
)
/
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m] offset 1h))
> 0.30
```

---

## 8. Mock Data Label Patterns

For the presentation mock data, ensure these labels are present:

**Required Labels:**
- `namespace`: e.g., "production", "staging", "development"
- `pod`: e.g., "api-server-xyz", "web-app-abc"
- `container`: e.g., "app", "sidecar"
- `service_name`: e.g., "payment-api", "user-service", "notification-worker"
- `environment`: e.g., "production", "staging", "dev"
- `team`: e.g., "platform", "payments", "growth"
- `cost_center`: e.g., "engineering", "marketing"

**HTTP Request Labels:**
- `status`: e.g., "200", "404", "500"
- `method`: e.g., "GET", "POST"
- `endpoint`: e.g., "/api/users", "/checkout"
