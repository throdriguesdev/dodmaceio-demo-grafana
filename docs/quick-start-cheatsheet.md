# FinOps Demo - Quick Start Cheatsheet

## 🚀 5-Minute Setup

```bash
cd finops-grafana-demo
docker-compose up -d
```

**Access Points:**
- Grafana: http://localhost:3000 (admin / finops123)
- Prometheus: http://localhost:9090
- Mock Metrics: http://localhost:9100/metrics

---

## 📊 Dashboard Quick Reference

### 1. Resource Utilization & Rightsizing
**UID:** `finops-rightsizing`

**Key Panels:**
- Over-Provisioned Pods Count (< 20% CPU usage)
- CPU Utilization vs Request %
- Total Wasted CPU Cores
- Top Over-Provisioned Pods Table

**What to Look For:**
- Pods consistently < 30% utilization → rightsize
- Large gaps between request and usage → over-allocation
- Non-prod environments using production-level resources

**Demo Talking Points:**
> "These 7 pods are using less than 20% of their allocated CPU. That's $200/month in waste we can eliminate with simple rightsizing."

---

### 2. Idle Resources Detection
**UID:** `finops-idle-resources`

**Key Panels:**
- Idle Pods (24h < 5% CPU)
- After-Hours Idle Pods (7PM-7AM)
- Weekend Idle Pods
- Idle Resources Table (P95 CPU < 5%, 7 days)

**What to Look For:**
- After-hours drop in non-production environments
- Weekend traffic patterns in dev/staging
- Pods with P95 CPU < 5% for a week

**Demo Talking Points:**
> "Look at this pattern - staging environment drops to near-zero CPU after 7 PM every day. Scheduled shutdown would save us 50% on non-prod costs."

---

### 3. Unit Economics - Cost per Transaction
**UID:** `finops-unit-economics`

**Key Panels:**
- Successful Transactions per Second (business metric)
- CPU Consumption (cost metric)
- CPU Seconds per 1000 Requests (unit cost)
- Service Efficiency Ranking (higher = better)
- Most Expensive Services Table

**What to Look For:**
- Services with 5x+ average cost per transaction
- Low efficiency scores (< 50 requests/CPU)
- Correlation breakdowns (high CPU, low transactions)

**Demo Talking Points:**
> "Payment-api processes 150 req/sec on 0.3 CPU cores. Legacy-monolith processes 30 req/sec on 8 cores. Same work, 25x the cost. That's your optimization target."

---

## 🎯 Key PromQL Queries (Copy-Paste Ready)

### Over-Provisioned Pods
```promql
(
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod)
  /
  sum(kube_pod_container_resource_requests{resource="cpu", unit="core"}) by (namespace, pod)
) * 100 < 20
```

### Idle Resources (P95 < 5%)
```promql
quantile_over_time(0.95,
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (pod)[7d:1h]
) < 0.05
```

### Unit Cost (CPU per 1K requests)
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
  /
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
) * 1000
```

### Service Efficiency Ranking
```promql
sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
/
sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
```

---

## 🔧 Mock Data Services

| Service | Environment | Base RPS | Efficiency | Scenario |
|---------|-------------|----------|------------|----------|
| payment-api | production | 150 | High | Efficient baseline |
| user-service | production | 200 | Medium | Average efficiency |
| notification-worker | production | 50 | Low | Needs optimization |
| legacy-monolith | production | 30 | Very Low | Prime target |
| staging-web-app | staging | 20 | Medium | Idle after hours |
| staging-api | staging | 15 | Medium | Idle after hours |
| dev-test-service | development | 5 | High | Idle weekends + nights |
| analytics-api | production | 80 | Medium | Standard service |

**Time Patterns:**
- Business hours (9 AM - 5 PM): 100% traffic
- Evening (5 PM - 10 PM): 50% traffic
- Night (10 PM - 7 AM): 20% traffic
- Staging/Dev after 7 PM: 5% traffic
- Dev on weekends: 2% traffic

---

## 💰 ROI Calculations (For Presentation)

### Rightsizing Example
```
Before: 8 cores allocated @ $0.04/core-hour × 730 hours = $233.60/month
After:  3 cores allocated @ $0.04/core-hour × 730 hours = $87.60/month
Savings: $146/month per service
```

### Idle Resource Example
```
Staging environment: 10 cores × $0.04/core-hour × 730 hours = $292/month
With 12h/day shutdown: 10 cores × $0.04 × 365 hours = $146/month
Savings: 50% = $146/month
```

### Unit Economics Example
```
Legacy-monolith: 8 cores for 30 req/sec = 0.27 cores per req/sec
Payment-api: 0.3 cores for 150 req/sec = 0.002 cores per req/sec
Legacy is 135x less efficient!

If optimized to match payment-api efficiency:
30 req/sec × 0.002 cores = 0.06 cores needed (vs 8 currently)
Savings: (8 - 0.06) cores × $0.04 × 730 = $231.73/month
```

---

## 🎤 Presentation Flow (20 min)

| Time | Topic | Dashboard | Key Message |
|------|-------|-----------|-------------|
| 0-3 min | Intro + Problem | None | Cloud costs are a black box |
| 3-5 min | LGTM Stack | Architecture slide | Observability = FinOps |
| 5-10 min | Rightsizing | #1 Rightsizing | P95 metrics reveal waste |
| 10-13 min | Idle Resources | #2 Idle Detection | Schedule shutdowns save 50% |
| 13-17 min | Unit Economics | #3 Unit Economics | Find inefficient services |
| 17-19 min | Feedback Loop | None | Make cost a continuous metric |
| 19-20 min | Q&A | Thank you slide | Share repo, take questions |

---

## 🐛 Emergency Troubleshooting

### Dashboard shows "No data"
```bash
# Check if mock data is running
curl http://localhost:9100/metrics | grep container_cpu

# Check Prometheus scraping
curl http://localhost:9090/api/v1/targets

# Restart if needed
docker-compose restart mock-metrics prometheus
```

### Grafana won't load dashboards
```bash
# Check dashboard files are mounted
docker-compose exec grafana ls /var/lib/grafana/dashboards

# Restart Grafana
docker-compose restart grafana
```

### Metrics look unrealistic
```bash
# Check current time patterns
date  # Should show hour of day

# Mock data varies by time:
# - 9 AM - 5 PM: High traffic
# - After 7 PM: Low traffic (staging/dev near zero)
```

---

## 📦 What to Share After Presentation

1. **GitHub Repo Link** (this directory)
2. **Dashboards** (`dashboards/` directory)
3. **Query Collection** (`queries/promql-finops-queries.md`)
4. **Blog Post** (write after the talk)
5. **Slides** (export to PDF, share on SlideShare)

---

## 🎯 Three Sentence Summary

> "Your observability stack—Grafana, Prometheus, OpenTelemetry—can cut cloud costs by 30-50% without writing new code. Use P95 metrics to rightsize, identify idle resources for scheduled shutdown, and calculate unit economics to find inefficient services. Make cost a first-class metric alongside latency and errors."

---

## 📚 Further Reading

- FinOps Foundation: https://www.finops.org/
- Prometheus Best Practices: https://prometheus.io/docs/practices/naming/
- OpenTelemetry: https://opentelemetry.io/
- Grafana FinOps Dashboard Templates: https://grafana.com/grafana/dashboards/

---

**Pro Tip:** Run this demo for 24 hours before your presentation to accumulate realistic time-series data!
