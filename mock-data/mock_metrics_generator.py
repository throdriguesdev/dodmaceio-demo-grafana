#!/usr/bin/env python3
"""
Enhanced Mock Prometheus Metrics Generator for FinOps Demo

This script generates realistic mock Prometheus metrics including:
- Container resource usage
- Cloud service costs (EC2, RDS, S3, Lambda, etc.)
- Monthly cost trends
- Environment and service-level cost tracking

Usage:
    python mock_metrics_generator.py

The script exposes metrics on http://localhost:9100/metrics
which can be scraped by Prometheus.
"""

from prometheus_client import start_http_server, Gauge, Counter
import random
import time
import math
from datetime import datetime, timedelta
import calendar

# Define the services with different efficiency profiles
SERVICES = {
    "payment-api": {
        "efficiency": "high",
        "base_rps": 150,
        "cpu_per_req": 0.002,
        "memory_mb": 512,
        "environment": "production",
        "team": "payments",
        "cloud_service": "eks"  # Runs on EKS
    },
    "user-service": {
        "efficiency": "medium",
        "base_rps": 200,
        "cpu_per_req": 0.008,
        "memory_mb": 1024,
        "environment": "production",
        "team": "identity",
        "cloud_service": "eks"
    },
    "notification-worker": {
        "efficiency": "low",
        "base_rps": 50,
        "cpu_per_req": 0.025,
        "memory_mb": 2048,
        "environment": "production",
        "team": "messaging",
        "cloud_service": "eks"
    },
    "analytics-api": {
        "efficiency": "medium",
        "base_rps": 80,
        "cpu_per_req": 0.010,
        "memory_mb": 1536,
        "environment": "production",
        "team": "analytics",
        "cloud_service": "eks"
    },
    "staging-web-app": {
        "efficiency": "medium",
        "base_rps": 20,
        "cpu_per_req": 0.005,
        "memory_mb": 512,
        "environment": "staging",
        "team": "platform",
        "cloud_service": "eks",
        "idle_after_hours": True
    },
    "staging-api": {
        "efficiency": "medium",
        "base_rps": 15,
        "cpu_per_req": 0.004,
        "memory_mb": 256,
        "environment": "staging",
        "team": "platform",
        "cloud_service": "eks",
        "idle_after_hours": True
    },
    "dev-test-service": {
        "efficiency": "high",
        "base_rps": 5,
        "cpu_per_req": 0.003,
        "memory_mb": 256,
        "environment": "development",
        "team": "platform",
        "cloud_service": "eks",
        "idle_weekends": True,
        "idle_after_hours": True
    },
    "legacy-monolith": {
        "efficiency": "very_low",
        "base_rps": 30,
        "cpu_per_req": 0.050,
        "memory_mb": 4096,
        "environment": "production",
        "team": "core",
        "cloud_service": "ec2"  # Runs on EC2
    },
    "auth-service": {
        "efficiency": "high",
        "base_rps": 180,
        "cpu_per_req": 0.003,
        "memory_mb": 768,
        "environment": "production",
        "team": "identity",
        "cloud_service": "eks"
    },
    "data-pipeline": {
        "efficiency": "medium",
        "base_rps": 40,
        "cpu_per_req": 0.015,
        "memory_mb": 2048,
        "environment": "production",
        "team": "analytics",
        "cloud_service": "eks"
    },
    "staging-batch-processor": {
        "efficiency": "low",
        "base_rps": 8,
        "cpu_per_req": 0.020,
        "memory_mb": 1024,
        "environment": "staging",
        "team": "platform",
        "cloud_service": "eks",
        "idle_after_hours": True,
        "idle_weekends": True
    },
    "staging-cache-warmer": {
        "efficiency": "medium",
        "base_rps": 10,
        "cpu_per_req": 0.006,
        "memory_mb": 512,
        "environment": "staging",
        "team": "platform",
        "cloud_service": "eks",
        "idle_after_hours": True,
        "idle_weekends": True
    },
    "dev-frontend": {
        "efficiency": "medium",
        "base_rps": 3,
        "cpu_per_req": 0.004,
        "memory_mb": 384,
        "environment": "development",
        "team": "frontend",
        "cloud_service": "eks",
        "idle_weekends": True,
        "idle_after_hours": True
    },
    "dev-backend": {
        "efficiency": "medium",
        "base_rps": 4,
        "cpu_per_req": 0.005,
        "memory_mb": 512,
        "environment": "development",
        "team": "backend",
        "cloud_service": "eks",
        "idle_weekends": True,
        "idle_after_hours": True
    }
}

# Cloud service costs and configurations
CLOUD_SERVICES = {
    "ec2": {
        "production": {
            "instance_types": ["t3.xlarge", "t3.2xlarge", "m5.xlarge"],
            "count": 8,
            "hourly_rate": 0.0832,  # Average across instance types
            "monthly_growth_rate": 0.05  # 5% monthly growth
        },
        "staging": {
            "instance_types": ["t3.medium", "t3.large"],
            "count": 3,
            "hourly_rate": 0.0416,
            "monthly_growth_rate": 0.02
        },
        "development": {
            "instance_types": ["t3.small", "t3.medium"],
            "count": 2,
            "hourly_rate": 0.0208,
            "monthly_growth_rate": 0.01
        }
    },
    "eks": {
        "production": {
            "node_count": 12,
            "hourly_rate": 0.10,
            "monthly_growth_rate": 0.08
        },
        "staging": {
            "node_count": 4,
            "hourly_rate": 0.10,
            "monthly_growth_rate": 0.03
        },
        "development": {
            "node_count": 2,
            "hourly_rate": 0.10,
            "monthly_growth_rate": 0.01
        }
    },
    "rds": {
        "production": {
            "instance_types": ["db.r5.xlarge", "db.r5.2xlarge"],
            "count": 3,
            "hourly_rate": 0.50,
            "monthly_growth_rate": 0.03
        },
        "staging": {
            "instance_types": ["db.t3.medium"],
            "count": 1,
            "hourly_rate": 0.136,
            "monthly_growth_rate": 0.01
        },
        "development": {
            "instance_types": ["db.t3.small"],
            "count": 1,
            "hourly_rate": 0.068,
            "monthly_growth_rate": 0.0
        }
    },
    "s3": {
        "production": {
            "storage_gb": 5000,
            "requests_per_month": 50000000,
            "transfer_gb": 2000,
            "monthly_growth_rate": 0.10
        },
        "staging": {
            "storage_gb": 500,
            "requests_per_month": 5000000,
            "transfer_gb": 200,
            "monthly_growth_rate": 0.05
        },
        "development": {
            "storage_gb": 100,
            "requests_per_month": 500000,
            "transfer_gb": 50,
            "monthly_growth_rate": 0.02
        }
    },
    "lambda": {
        "production": {
            "invocations_per_month": 100000000,
            "avg_duration_ms": 250,
            "avg_memory_mb": 512,
            "monthly_growth_rate": 0.15
        },
        "staging": {
            "invocations_per_month": 10000000,
            "avg_duration_ms": 250,
            "avg_memory_mb": 512,
            "monthly_growth_rate": 0.05
        },
        "development": {
            "invocations_per_month": 1000000,
            "avg_duration_ms": 250,
            "avg_memory_mb": 512,
            "monthly_growth_rate": 0.02
        }
    },
    "cloudwatch": {
        "production": {"monthly_base_cost": 120, "monthly_growth_rate": 0.05},
        "staging": {"monthly_base_cost": 30, "monthly_growth_rate": 0.02},
        "development": {"monthly_base_cost": 15, "monthly_growth_rate": 0.01}
    },
    "elasticache": {
        "production": {
            "instance_types": ["cache.r5.large"],
            "count": 2,
            "hourly_rate": 0.188,
            "monthly_growth_rate": 0.02
        },
        "staging": {
            "instance_types": ["cache.t3.micro"],
            "count": 1,
            "hourly_rate": 0.017,
            "monthly_growth_rate": 0.0
        }
    }
}

# Kubernetes resource requests (often over-provisioned)
RESOURCE_REQUESTS = {
    "payment-api": {"cpu": 1.0, "memory": 1024},
    "user-service": {"cpu": 2.0, "memory": 2048},
    "notification-worker": {"cpu": 3.0, "memory": 4096},
    "analytics-api": {"cpu": 2.0, "memory": 2048},
    "staging-web-app": {"cpu": 1.0, "memory": 1024},
    "staging-api": {"cpu": 0.5, "memory": 512},
    "dev-test-service": {"cpu": 0.5, "memory": 512},
    "legacy-monolith": {"cpu": 8.0, "memory": 8192},
    "auth-service": {"cpu": 1.5, "memory": 1536},
    "data-pipeline": {"cpu": 2.5, "memory": 3072},
    "staging-batch-processor": {"cpu": 2.0, "memory": 2048},
    "staging-cache-warmer": {"cpu": 1.0, "memory": 1024},
    "dev-frontend": {"cpu": 0.5, "memory": 768},
    "dev-backend": {"cpu": 0.75, "memory": 1024}
}

# Pricing constants (AWS us-east-1)
PRICING = {
    "s3_storage_per_gb": 0.023,  # Standard storage
    "s3_requests_per_1000": 0.0004,  # PUT/POST requests
    "s3_transfer_per_gb": 0.09,  # Data transfer out
    "lambda_per_million_requests": 0.20,
    "lambda_per_gb_second": 0.0000166667,
}

# Create Prometheus metrics
# Container metrics
cpu_usage = Gauge('container_cpu_usage_seconds_total',
                  'CPU usage in seconds',
                  ['namespace', 'pod', 'container', 'service_name', 'environment', 'team'])

memory_usage = Gauge('container_memory_working_set_bytes',
                     'Memory usage in bytes',
                     ['namespace', 'pod', 'container', 'service_name', 'environment', 'team'])

cpu_requests = Gauge('kube_pod_container_resource_requests',
                     'Resource requests',
                     ['resource', 'unit', 'namespace', 'pod', 'container'])

http_requests = Counter('http_requests_total',
                       'Total HTTP requests',
                       ['service_name', 'status', 'method', 'endpoint', 'environment'])

# Cloud cost metrics
cloud_cost_hourly = Gauge('cloud_cost_hourly_usd',
                         'Estimated hourly cloud cost in USD',
                         ['cloud_service', 'environment', 'resource_type'])

cloud_cost_monthly = Gauge('cloud_cost_monthly_usd',
                          'Estimated monthly cloud cost in USD',
                          ['cloud_service', 'environment', 'resource_type'])

cloud_cost_total_monthly = Gauge('cloud_cost_total_monthly_usd',
                                'Total monthly cloud cost by environment',
                                ['environment'])

cloud_resource_count = Gauge('cloud_resource_count',
                            'Number of cloud resources',
                            ['cloud_service', 'environment', 'resource_type'])

# Historical monthly costs (simulated)
cloud_cost_monthly_historical = Gauge('cloud_cost_monthly_historical_usd',
                                     'Historical monthly costs',
                                     ['environment', 'month', 'year'])


def get_current_hour():
    """Get current hour (0-23)"""
    return datetime.now().hour


def get_day_of_week():
    """Get day of week (0=Monday, 6=Sunday)"""
    return datetime.now().weekday()


def is_after_hours():
    """Check if current time is after hours (7 PM - 7 AM)"""
    hour = get_current_hour()
    return hour >= 19 or hour < 7


def is_weekend():
    """Check if current day is weekend"""
    return get_day_of_week() >= 5


def calculate_traffic_multiplier():
    """Calculate traffic multiplier based on time of day"""
    hour = get_current_hour()

    # Business hours peak (9 AM - 5 PM)
    if 9 <= hour < 17:
        return 1.0 + random.uniform(-0.1, 0.2)
    # Early morning / late evening
    elif 6 <= hour < 9 or 17 <= hour < 22:
        return 0.5 + random.uniform(-0.1, 0.1)
    # Night time
    else:
        return 0.2 + random.uniform(-0.05, 0.05)


def calculate_historical_monthly_costs():
    """Calculate historical costs for the last 6 months with growth trends"""
    now = datetime.now()

    for months_ago in range(6, 0, -1):
        # Calculate the month
        target_date = now - timedelta(days=months_ago * 30)
        month = target_date.month
        year = target_date.year

        for env in ["production", "staging", "development"]:
            total_cost = 0

            # Calculate cost for each cloud service for that month
            for service_name, service_config in CLOUD_SERVICES.items():
                if env not in service_config:
                    continue

                config = service_config[env]
                monthly_cost = 0

                # Apply reverse growth to simulate past costs
                growth_factor = (1 + config.get("monthly_growth_rate", 0)) ** months_ago

                if service_name in ["ec2", "eks", "rds", "elasticache"]:
                    # Compute-based services
                    count = config.get("count", config.get("node_count", 1))
                    hourly_rate = config["hourly_rate"]
                    hours_in_month = calendar.monthrange(year, month)[1] * 24

                    # Apply idle reduction for non-prod environments
                    if env != "production" and service_name in ["ec2", "eks"]:
                        hours_in_month *= 0.5  # Assume 50% uptime

                    monthly_cost = count * hourly_rate * hours_in_month / growth_factor

                elif service_name == "s3":
                    # Storage-based service
                    storage_gb = config["storage_gb"] / growth_factor
                    requests = config["requests_per_month"] / growth_factor
                    transfer_gb = config["transfer_gb"] / growth_factor

                    monthly_cost = (
                        storage_gb * PRICING["s3_storage_per_gb"] +
                        (requests / 1000) * PRICING["s3_requests_per_1000"] +
                        transfer_gb * PRICING["s3_transfer_per_gb"]
                    )

                elif service_name == "lambda":
                    # Serverless service
                    invocations = config["invocations_per_month"] / growth_factor
                    duration_ms = config["avg_duration_ms"]
                    memory_mb = config["avg_memory_mb"]

                    gb_seconds = (invocations * duration_ms / 1000) * (memory_mb / 1024)

                    monthly_cost = (
                        (invocations / 1000000) * PRICING["lambda_per_million_requests"] +
                        gb_seconds * PRICING["lambda_per_gb_second"]
                    )

                elif service_name == "cloudwatch":
                    monthly_cost = config["monthly_base_cost"] / growth_factor

                total_cost += monthly_cost

            # Set the historical metric
            cloud_cost_monthly_historical.labels(
                environment=env,
                month=str(month),
                year=str(year)
            ).set(total_cost)


def update_cloud_costs():
    """Update cloud service cost metrics"""
    env_totals = {"production": 0, "staging": 0, "development": 0}

    for service_name, service_config in CLOUD_SERVICES.items():
        for env, config in service_config.items():
            # Calculate cost based on service type
            hourly_cost = 0
            resource_count = 0
            resource_type = "instance"

            if service_name in ["ec2", "rds", "elasticache"]:
                # Compute instances
                count = config.get("count", 1)
                hourly_rate = config["hourly_rate"]
                hourly_cost = count * hourly_rate
                resource_count = count
                resource_type = config.get("instance_types", ["unknown"])[0] if "instance_types" in config else "instance"

                # Apply idle reduction for non-prod
                if env != "production" and service_name == "ec2":
                    if is_after_hours():
                        hourly_cost *= 0.2  # 80% reduction after hours
                    if is_weekend():
                        hourly_cost *= 0.1  # 90% reduction on weekends

            elif service_name == "eks":
                # EKS nodes
                count = config["node_count"]
                hourly_rate = config["hourly_rate"]
                hourly_cost = count * hourly_rate
                resource_count = count
                resource_type = "node"

                # Apply idle reduction for non-prod
                if env != "production":
                    if is_after_hours():
                        hourly_cost *= 0.3
                    if is_weekend():
                        hourly_cost *= 0.15

            elif service_name == "s3":
                # Storage costs (converted to hourly)
                storage_gb = config["storage_gb"]
                requests_per_hour = config["requests_per_month"] / 730  # Average hours per month
                transfer_gb_per_hour = config["transfer_gb"] / 730

                hourly_cost = (
                    (storage_gb * PRICING["s3_storage_per_gb"] / 730) +
                    (requests_per_hour / 1000) * PRICING["s3_requests_per_1000"] +
                    (transfer_gb_per_hour * PRICING["s3_transfer_per_gb"])
                )
                resource_count = 1
                resource_type = "bucket"

            elif service_name == "lambda":
                # Serverless costs (converted to hourly)
                invocations_per_hour = config["invocations_per_month"] / 730
                duration_ms = config["avg_duration_ms"]
                memory_mb = config["avg_memory_mb"]

                gb_seconds = (invocations_per_hour * duration_ms / 1000) * (memory_mb / 1024)

                hourly_cost = (
                    (invocations_per_hour / 1000000) * PRICING["lambda_per_million_requests"] +
                    gb_seconds * PRICING["lambda_per_gb_second"]
                )
                resource_count = int(invocations_per_hour / 100)  # Approximate concurrent executions
                resource_type = "function"

            elif service_name == "cloudwatch":
                # Monitoring costs
                hourly_cost = config["monthly_base_cost"] / 730
                resource_count = 1
                resource_type = "logs"

            # Add some randomness (±5%)
            hourly_cost *= random.uniform(0.95, 1.05)

            # Set metrics
            cloud_cost_hourly.labels(
                cloud_service=service_name,
                environment=env,
                resource_type=resource_type
            ).set(hourly_cost)

            monthly_cost = hourly_cost * 730  # Average hours per month
            cloud_cost_monthly.labels(
                cloud_service=service_name,
                environment=env,
                resource_type=resource_type
            ).set(monthly_cost)

            cloud_resource_count.labels(
                cloud_service=service_name,
                environment=env,
                resource_type=resource_type
            ).set(resource_count)

            env_totals[env] += monthly_cost

    # Set total monthly costs per environment
    for env, total in env_totals.items():
        cloud_cost_total_monthly.labels(environment=env).set(total)


def generate_http_requests(service_name, config):
    """Generate HTTP request metrics"""
    base_rps = config["base_rps"]
    environment = config["environment"]

    # Apply time-based multiplier
    multiplier = calculate_traffic_multiplier()

    # Apply after-hours idle pattern
    if config.get("idle_after_hours", False) and is_after_hours():
        multiplier *= 0.05

    # Apply weekend idle pattern
    if config.get("idle_weekends", False) and is_weekend():
        multiplier *= 0.02

    # Add some randomness
    actual_rps = base_rps * multiplier * random.uniform(0.8, 1.2)

    # Generate requests with status distribution
    success_requests = actual_rps * 0.95
    client_errors = actual_rps * 0.04
    server_errors = actual_rps * 0.01

    # Increment counters
    http_requests.labels(
        service_name=service_name,
        status="200",
        method="GET",
        endpoint="/api/endpoint",
        environment=environment
    ).inc(success_requests)

    http_requests.labels(
        service_name=service_name,
        status="404",
        method="GET",
        endpoint="/api/endpoint",
        environment=environment
    ).inc(client_errors)

    http_requests.labels(
        service_name=service_name,
        status="500",
        method="POST",
        endpoint="/api/endpoint",
        environment=environment
    ).inc(server_errors)

    return actual_rps


def update_metrics():
    """Update all metrics"""
    for service_name, config in SERVICES.items():
        environment = config["environment"]
        namespace = f"{environment}-ns"
        pod_name = f"{service_name}-xyz123"
        container_name = "app"
        team = config["team"]

        # Generate HTTP traffic
        actual_rps = generate_http_requests(service_name, config)

        # Calculate CPU usage based on requests and efficiency
        cpu_per_req = config["cpu_per_req"]
        base_cpu = actual_rps * cpu_per_req

        # Add some CPU baseline for the service itself (overhead)
        overhead_cpu = 0.05 if environment == "production" else 0.02
        actual_cpu = base_cpu + overhead_cpu + random.uniform(-0.01, 0.01)

        # Ensure CPU doesn't go negative
        actual_cpu = max(0.001, actual_cpu)

        # Update CPU metric
        cpu_usage.labels(
            namespace=namespace,
            pod=pod_name,
            container=container_name,
            service_name=service_name,
            environment=environment,
            team=team
        ).set(actual_cpu)

        # Calculate memory usage (more stable than CPU)
        base_memory_mb = config["memory_mb"]
        load_factor = min(actual_rps / config["base_rps"], 2.0)
        actual_memory_mb = base_memory_mb * (0.7 + 0.3 * load_factor)
        actual_memory_mb += random.uniform(-50, 50)
        actual_memory_bytes = actual_memory_mb * 1024 * 1024

        memory_usage.labels(
            namespace=namespace,
            pod=pod_name,
            container=container_name,
            service_name=service_name,
            environment=environment,
            team=team
        ).set(actual_memory_bytes)

        # Set resource requests (static allocation)
        requests = RESOURCE_REQUESTS[service_name]

        cpu_requests.labels(
            resource="cpu",
            unit="core",
            namespace=namespace,
            pod=pod_name,
            container=container_name
        ).set(requests["cpu"])

        cpu_requests.labels(
            resource="memory",
            unit="byte",
            namespace=namespace,
            pod=pod_name,
            container=container_name
        ).set(requests["memory"] * 1024 * 1024)

    # Update cloud costs
    update_cloud_costs()


def main():
    """Main function to start the metrics server"""
    print("Starting Enhanced Mock Prometheus Metrics Generator for FinOps Demo")
    print("=" * 70)
    print("\nExposing metrics on http://localhost:9100/metrics")
    print("\nService Configuration:")
    print("-" * 70)
    for service, config in SERVICES.items():
        print(f"{service:25} | Env: {config['environment']:12} | "
              f"Base RPS: {config['base_rps']:4} | "
              f"Team: {config['team']}")
    print("-" * 70)
    print("\nCloud Services Configured:")
    print("-" * 70)
    for service in CLOUD_SERVICES.keys():
        print(f"  • {service.upper()}")
    print("-" * 70)
    print("\nKey FinOps Scenarios Demonstrated:")
    print("  • Over-provisioned resources")
    print("  • Idle resources in non-prod (after hours & weekends)")
    print("  • Service efficiency variations")
    print("  • Cloud service cost breakdowns (EC2, EKS, RDS, S3, Lambda, etc.)")
    print("  • Monthly cost trends and historical data")
    print("  • Environment-based cost analysis")
    print("\nGenerating 6 months of historical cost data...")

    # Generate historical costs on startup
    calculate_historical_monthly_costs()
    print("✓ Historical data generated")

    print("\nPress Ctrl+C to stop")
    print("=" * 70)

    # Start the HTTP server to expose metrics
    start_http_server(9100)

    # Update metrics every 5 seconds
    while True:
        update_metrics()
        time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
        print("Metrics generator stopped.")
