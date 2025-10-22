# FinOps Grafana Demo for DevOps Days Maceió

A complete demonstration environment for presenting **Observability-Driven FinOps** using Grafana, Prometheus, and mocked metrics data. Perfect for a 20-minute DevOps Days presentation on reducing cloud costs through monitoring and observability.

## 🎯 What This Demo Includes

### 📊 Three Pre-Built Grafana Dashboards

1. **Resource Utilization & Rightsizing**
   - Identify over-provisioned pods (using < 20% of CPU requests)
   - Visualize CPU/Memory utilization vs allocation
   - Calculate total wasted resources across environments
   - Compare production vs non-production consumption

2. **Idle Resources Detection**
   - Detect pods with P95 CPU < 5% over 7 days
   - Identify after-hours idle resources (7 PM - 7 AM)
   - Flag weekend idle instances in non-production
   - Track idle resource trends by environment

3. **Unit Economics - Cost per Transaction**
   - Correlate business metrics (requests/sec) with resource consumption
   - Calculate CPU seconds per 1000 requests
   - Rank services by cost efficiency
   - Identify the most expensive services per transaction

### 🔧 Mock Data Generator

A Python-based Prometheus exporter that simulates realistic metrics for 8 different services with varying efficiency profiles:

- **High Efficiency**: `payment-api` (optimized, low cost per transaction)
- **Medium Efficiency**: `user-service`, `analytics-api`
- **Low Efficiency**: `notification-worker`, `legacy-monolith` (targets for optimization)
- **Idle Resources**: `staging-*`, `dev-*` (demonstrate after-hours and weekend waste)

The generator includes time-based patterns:
- Business hours traffic peaks (9 AM - 5 PM)
- After-hours reduction
- Weekend idle periods for non-production environments

### 📚 PromQL Query Collection

A comprehensive markdown file with 50+ production-ready PromQL queries organized by scenario:
- Resource utilization and rightsizing
- Idle resource detection
- Unit economics calculations
- Environment comparisons
- Waste detection
- Trend analysis
- Alerting queries

---

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- 4GB free RAM
- Ports 3000, 9090, 9100 available

### Option 1: Docker Compose (Recommended)

1. **Start the full stack:**
   ```bash
   cd finops-grafana-demo
   docker-compose up -d
   ```

2. **Access the dashboards:**
   - Grafana: http://localhost:3000
   - Username: `admin`
   - Password: `finops123`
   - Dashboards will be available in the "FinOps" folder

3. **Verify data is flowing:**
   - Prometheus: http://localhost:9090
   - Mock metrics: http://localhost:9100/metrics

### Option 2: Local Python Script (For Development)

1. **Install dependencies:**
   ```bash
   cd mock-data
   pip install -r requirements.txt
   ```

2. **Run the mock data generator:**
   ```bash
   python mock_metrics_generator.py
   ```

3. **Configure Prometheus** to scrape `localhost:9100`

4. **Import dashboards** manually from the `dashboards/` directory

---

## 📁 Project Structure

```
finops-grafana-demo/
├── dashboards/                          # Grafana dashboard JSON files
│   ├── 1-resource-utilization-rightsizing.json
│   ├── 2-idle-resources-detection.json
│   └── 3-unit-economics-cost-per-transaction.json
│
├── queries/                             # PromQL query collection
│   └── promql-finops-queries.md
│
├── mock-data/                           # Mock metrics generator
│   ├── mock_metrics_generator.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── prometheus/                          # Prometheus config
│   └── prometheus.yml
│
├── grafana/                             # Grafana provisioning
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml
│       └── dashboards/
│           └── dashboards.yml
│
├── docs/                                # Presentation materials
│   └── presentation-guide.md
│
├── docker-compose.yml                   # Full stack orchestration
└── README.md                            # This file
```

---

## 🎤 Using This Demo for Your Presentation

### Presentation Flow (20 minutes)

**Minutes 0-5: Introduction & Problem Statement**
- Start with Grafana showing the **Unit Economics** dashboard
- Explain the challenge: "We have monitoring, but are we using it for cost optimization?"

**Minutes 5-10: Rightsizing Deep Dive**
- Switch to **Resource Utilization & Rightsizing** dashboard
- Point out the "Over-Provisioned Pods Count" gauge
- Show the table with pods using < 20% CPU
- Calculate potential savings: "If we rightsize these 5 pods from 2 cores to 0.5 cores..."

**Minutes 10-13: Idle Resources**
- Switch to **Idle Resources Detection** dashboard
- Highlight the after-hours idle pods (staging/dev)
- Show the time-series graphs proving they're idle 7 PM - 7 AM
- Propose: "Scheduled shutdown saves 50% on non-production costs"

**Minutes 13-17: Unit Economics**
- Return to **Unit Economics** dashboard
- Compare `payment-api` (efficient) vs `legacy-monolith` (inefficient)
- Show the "CPU per 1K requests" metric
- Explain: "Both handle requests, but legacy uses 25x more CPU per transaction"

**Minutes 17-19: FinOps Culture & Feedback Loop**
- Emphasize this isn't one-time analysis
- Show how these dashboards feed into:
  - Automated scaling policies
  - Engineering sprint planning
  - Architecture decisions

**Minutes 19-20: Q&A**

### Demo Tips

1. **Let the dashboards auto-refresh** - The mock data generator creates realistic patterns
2. **Zoom in on specific time ranges** - Show how after-hours traffic drops
3. **Compare services side-by-side** - Visual comparison is powerful
4. **Have the PromQL queries ready** - Audiences love seeing the actual queries

---

## 🔍 Key Metrics Explained

### CPU Utilization vs Request (%)
```promql
(
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (namespace, pod)
  /
  sum(kube_pod_container_resource_requests{resource="cpu"}) by (namespace, pod)
) * 100
```
**What it shows:** How much of the allocated CPU is actually being used
**Action threshold:** < 30% = rightsizing candidate

### CPU Seconds per 1000 Requests
```promql
(
  sum(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (service_name)
  /
  sum(rate(http_requests_total{status="200"}[5m])) by (service_name)
) * 1000
```
**What it shows:** Cost efficiency of each service
**Action threshold:** Services with 5x+ the average need optimization

### Idle Resource Detection (P95 CPU < 5%)
```promql
quantile_over_time(0.95,
  avg(rate(container_cpu_usage_seconds_total{container!=""}[5m])) by (pod)[7d:1h]
) < 0.05
```
**What it shows:** Resources consistently idle for a week
**Action threshold:** P95 < 5% = decommission or schedule shutdown

---

## 🎨 Customizing for Your Environment

### Modify Mock Services

Edit `mock-data/mock_metrics_generator.py`:

```python
SERVICES = {
    "your-service-name": {
        "efficiency": "high",           # high, medium, low, very_low
        "base_rps": 100,                # Base requests per second
        "cpu_per_req": 0.005,           # CPU seconds per request
        "memory_mb": 512,               # Memory usage in MB
        "environment": "production",    # production, staging, development
        "idle_after_hours": False,      # Optional: idle after 7 PM
        "idle_weekends": False          # Optional: idle on weekends
    }
}
```

### Change Resource Requests

Edit the `RESOURCE_REQUESTS` dictionary to simulate different over-provisioning scenarios:

```python
RESOURCE_REQUESTS = {
    "your-service-name": {
        "cpu": 2.0,      # Allocated CPU cores
        "memory": 2048   # Allocated memory in MB
    }
}
```

### Adjust Time Patterns

Modify `calculate_traffic_multiplier()` to match your business patterns.

---

## 📖 Additional Resources

### Query Documentation
See `queries/promql-finops-queries.md` for:
- 50+ production-ready PromQL queries
- Organized by use case
- With explanations and thresholds

### Presentation Guide
See `docs/presentation-guide.md` for:
- Detailed slide-by-slide breakdown
- Speaker notes
- Talking points for each dashboard

---

## 🐛 Troubleshooting

### No data in Grafana dashboards

1. Check Prometheus is scraping metrics:
   ```bash
   curl http://localhost:9100/metrics
   ```
   You should see metrics like `container_cpu_usage_seconds_total`

2. Verify Prometheus targets are up:
   - Go to http://localhost:9090/targets
   - Both `prometheus` and `mock-metrics` should be "UP"

3. Check Grafana data source:
   - Go to Configuration → Data Sources
   - Test the Prometheus connection

### Dashboards showing "No data"

- Wait 1-2 minutes after startup for metrics to accumulate
- Adjust time range to "Last 5 minutes"
- Refresh the dashboard

### Mock data generator not starting

```bash
# Check logs
docker-compose logs mock-metrics

# Restart the container
docker-compose restart mock-metrics
```

---

## 🤝 Contributing

This is a demo project for DevOps Days presentations. Feel free to:
- Add more realistic service profiles
- Create additional dashboards
- Improve the mock data patterns
- Add more FinOps scenarios

---

## 📄 License

MIT License - feel free to use this for your presentations and workshops!

---

## 🙏 Credits

Created for **DevOps Days Maceió** presentation on **Observability-Driven FinOps**.

**Tech Stack:**
- Grafana (visualization)
- Prometheus (metrics storage)
- Python + prometheus_client (mock data)
- Docker Compose (orchestration)

---

## 📞 Support

For questions about this demo:
- Open an issue in the repository
- Reach out during/after the DevOps Days presentation

**Happy FinOps-ing! 💰📊**
