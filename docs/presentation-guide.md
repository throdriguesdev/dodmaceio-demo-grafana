# Presentation Guide: Observability-Driven FinOps

## DevOps Days Maceió - 20 Minute Talk

---

## 🎯 Presentation Overview

**Title:** Observability-Driven FinOps: Reducing Cloud Costs with Data

**Target Audience:** DevOps Engineers, SREs, Cloud Architects, Engineering Managers

**Duration:** 20 minutes (15-16 slides)

**Key Message:** Your observability stack (LGTM + OpenTelemetry) is not just for reliability—it's your most powerful FinOps tool.

---

## 📋 Pre-Presentation Checklist

### 1 Week Before
- [ ] Test the full demo environment
- [ ] Run through the presentation 2-3 times
- [ ] Prepare backup screenshots in case of technical issues
- [ ] Create a short demo video (optional fallback)

### 1 Day Before
- [ ] Start `docker-compose up -d` and let it run for 24h to accumulate data
- [ ] Take screenshots of key dashboards
- [ ] Test projector/screen sharing

### 30 Minutes Before
- [ ] Verify Grafana is accessible: http://localhost:3000
- [ ] Open all 3 dashboards in separate browser tabs
- [ ] Set time range to "Last 6 hours" on all dashboards
- [ ] Test switching between tabs smoothly
- [ ] Have PromQL query file open in VS Code
- [ ] Close all other applications (minimize distractions)

---

## 🗣️ Slide-by-Slide Breakdown

### Slide 1: Title (0:00 - 1:00)

**Visual:** Title slide with your name and DevOps Days Maceió logo

**Script:**
> "Good morning/afternoon! Cloud infrastructure has given us incredible agility, but it's also given us a new problem: cost complexity. Today, I'm going to show you how to use the observability tools you already have—Grafana, Prometheus, and OpenTelemetry—to dramatically reduce your cloud costs."

**Tip:** Keep it short, energetic. Smile!

---

### Slide 2: The FinOps Problem (1:00 - 3:00)

**Visual:** Diagram showing the "Cost Visibility Gap"
- Finance team: sees dollars, not services
- Engineering team: sees services, not dollars
- Gap in the middle

**Script:**
> "The challenge is simple but painful: Finance sees the bill growing 30% month-over-month. Engineering sees pods, containers, and metrics. There's a gap. Traditional cost management tools show you what you're spending, but they don't tell you WHY or HOW to fix it. That's where observability comes in."

**Key Points:**
- Cloud bills are opaque
- Engineers need technical context to optimize
- Finance needs to understand the 'why' behind costs

**Transition:**
> "The solution? The same tools we use for reliability—metrics, logs, and traces—can power FinOps."

---

### Slide 3: The LGTM Stack + OpenTelemetry (3:00 - 5:00)

**Visual:** Architecture diagram
- Services → OpenTelemetry Collector
- Mimir (Metrics), Loki (Logs), Tempo (Traces)
- Grafana on top

**Script:**
> "Here's our stack. You might already have this. The Grafana LGTM stack: Loki for logs, Grafana for visualization, Tempo for traces, and Mimir for long-term metrics storage. OpenTelemetry ensures all our data—regardless of source—is consistently labeled with the context we need: service name, team, environment, cost center."

**Key Points:**
- LGTM = unified observability
- OpenTelemetry = universal instrumentation standard
- **Critical:** All metrics must be tagged with cost-relevant labels

**Transition:**
> "Let's dive into the first big FinOps win: rightsizing."

---

### Slide 4-7: Rightsizing Deep Dive (5:00 - 10:00)

#### Slide 4: The Over-Provisioning Problem

**Visual:** Screenshot or diagram showing CPU allocation vs usage

**Script:**
> "We all over-provision. 'Better safe than sorry,' right? The problem is, we set resource requests once during deployment, and we forget about them. Meanwhile, our app's actual usage pattern looks nothing like what we allocated."

**Demo Action:** Switch to Grafana - **Resource Utilization & Rightsizing** dashboard

#### Slide 5: Live Demo - Over-Provisioned Pods

**Visual:** Live Grafana dashboard

**Script:**
> "Look at this gauge here: **7 over-provisioned pods**. These are pods using less than 20% of their CPU request. Let's look at the table below."

**Demo Actions:**
1. Point to the "Over-Provisioned Pods Count" gauge
2. Scroll to the table showing pods < 20% CPU
3. Highlight a specific pod: "staging-web-app is using 0.03 cores but has 1.0 cores allocated"

**Script:**
> "This pod has 1 full CPU core allocated, but it's using 3% of that. That's 0.97 cores completely wasted. If our cloud costs $0.04 per core-hour, that's $28/month per pod, just sitting idle."

**Calculation on slide/whiteboard:**
```
Wasted: 0.97 cores × $0.04/core-hour × 730 hours/month = $28.30/month
7 pods × $28.30 = $198/month in waste (from just this one inefficiency!)
```

#### Slide 6: P95 vs Average - Why Percentiles Matter

**Visual:** Graph comparing average vs P95 CPU usage

**Script:**
> "Here's the trap: if you rightsize based on average usage, you'll cause outages. You need to use P95 or P99 to capture peak load while ignoring extreme outliers. This query shows P95 CPU over 7 days. If your P95 is 0.4 cores and you allocated 2 cores, you can safely reduce to 0.5 cores with headroom."

**PromQL shown on slide:**
```promql
quantile_over_time(0.95,
  avg(rate(container_cpu_usage_seconds_total[5m])) by (pod)[7d:1h]
)
```

#### Slide 7: Actionable Insight - Rightsizing ROI

**Visual:** Before/After comparison

**Script:**
> "Here's the action plan from this dashboard:
> 1. Reduce staging-web-app from 1.0 to 0.25 cores
> 2. Reduce notification-worker from 3.0 to 1.0 cores
> 3. Reduce legacy-monolith from 8.0 to 3.0 cores
>
> Estimated monthly savings: $450. That's $5,400 annually, from 10 minutes of analysis."

**Transition:**
> "Rightsizing is great, but what about resources that aren't being used at all? Let's talk about idle resources."

---

### Slide 8-10: Idle Resources (10:00 - 13:00)

#### Slide 8: The Idle Resource Problem

**Visual:** Chart showing CPU usage dropping to near-zero after 7 PM

**Script:**
> "Non-production environments—staging, dev, QA—they're rarely used outside business hours. But they're running 24/7. That's 16 hours a day, plus weekends, of paying for resources that serve zero traffic."

**Demo Action:** Switch to Grafana - **Idle Resources Detection** dashboard

#### Slide 9: Live Demo - After-Hours Idle Detection

**Visual:** Live Grafana dashboard

**Demo Actions:**
1. Point to "After-Hours Idle Pods (7PM-7AM)" gauge
2. Show the time-series graphs for "Staging Environment - CPU Usage Pattern"
3. Highlight the drop after 7 PM

**Script:**
> "Look at this pattern. Every day, like clockwork, CPU drops to near-zero after 7 PM. This is the staging environment. No one is using it. Yet, it's costing us money."

**Show the table:**
> "This table shows pods with P95 CPU below 5% for the last 7 days. These are candidates for scheduled shutdown or decommissioning entirely."

#### Slide 10: Actionable Insight - Scheduled Shutdowns

**Visual:** Calendar/schedule diagram showing shutdown windows

**Script:**
> "The fix: scheduled shutdowns. Use Kubernetes CronJobs or cloud provider schedulers to scale down non-production environments:
> - Staging: Scale to zero from 8 PM - 6 AM (weekdays)
> - Dev: Scale to zero after 7 PM and all weekend
>
> Savings: 50% reduction in non-production costs. For most companies, that's 20-30% of total cloud spend."

**Transition:**
> "Now let's get sophisticated. Let's talk about unit economics."

---

### Slide 11-14: Unit Economics (13:00 - 17:00)

#### Slide 11: What is Unit Economics?

**Visual:** Formula diagram
```
Unit Cost = Resource Consumption / Business Value
          = CPU Used / Requests Processed
```

**Script:**
> "Rightsizing and idle detection are about waste. Unit economics is about efficiency. It answers the question: How much does it cost to process one transaction? This is where observability becomes truly powerful—correlating business metrics with infrastructure metrics."

#### Slide 12: Live Demo - Cost Per Transaction

**Demo Action:** Switch to Grafana - **Unit Economics** dashboard

**Demo Actions:**
1. Show the top two graphs side-by-side:
   - "Successful Transactions per Second (by Service)"
   - "CPU Consumption (by Service)"
2. Point to the middle graph: "CPU Seconds per 1000 Requests"

**Script:**
> "Top left: business value—requests per second. Top right: cost—CPU consumption. But the magic is here in the middle: **CPU seconds per 1000 requests**. This is our unit cost."

**Highlight two services:**
> "Look at payment-api: **2 CPU seconds per 1000 requests**. Now look at legacy-monolith: **50 CPU seconds per 1000 requests**. They both process requests, but the legacy system is **25 times more expensive per transaction**."

#### Slide 13: Service Efficiency Ranking

**Demo Action:** Scroll to the table "Service Efficiency Ranking"

**Script:**
> "This table ranks services by efficiency: requests per CPU core. Higher is better. Legacy-monolith is at the bottom with a score of 20. Payment-api is at the top with 500. This tells us exactly where to focus optimization efforts."

**Actionable Insight:**
> "If we can refactor legacy-monolith to match even the average efficiency (100 req/CPU), we'd save 80% of its infrastructure cost. That's the ROI justification for your next re-architecture project."

#### Slide 14: Business Case for Optimization

**Visual:** ROI calculation slide

**Script:**
> "Let's do the math. Legacy-monolith handles 30 req/sec, using 8 CPU cores, costing $5,760/year. If we optimize it to match user-service efficiency, it would need only 2 cores, costing $1,440/year. Savings: $4,320/year. And that's just one service."

---

### Slide 15: The FinOps Feedback Loop (17:00 - 18:30)

**Visual:** Circular diagram showing the feedback loop
1. **Observe** (Metrics, Dashboards, Alerts)
2. **Analyze** (Identify waste, inefficiency)
3. **Act** (Rightsize, Shutdown, Refactor)
4. **Automate** (HPA, Scheduled Scaling)
5. **Repeat**

**Script:**
> "This isn't a one-time audit. FinOps is continuous. These dashboards should:
> 1. Trigger alerts when waste is detected
> 2. Feed into sprint planning (which services to optimize)
> 3. Drive automation policies (HPA thresholds, scheduled scaling)
> 4. Be reviewed weekly in team retrospectives
>
> Make cost a first-class metric, just like latency and error rate."

---

### Slide 16: Key Takeaways (18:30 - 19:30)

**Visual:** Summary with 3-5 bullet points

**Script:**
> "Let's wrap up. Three key takeaways:
>
> 1. **Observability IS FinOps.** The same Prometheus, Grafana, and OpenTelemetry stack you use for monitoring can cut costs by 30-50%.
>
> 2. **Metrics + Labels = Power.** Tag everything with service_name, environment, team, and cost_center. This context is what makes cost data actionable.
>
> 3. **Start Small.** Pick one dashboard. Rightsizing is the easiest win. Then move to idle resources. Then unit economics. Each builds on the last.
>
> And remember: FinOps is everyone's job, not just finance. Engineers have the data and the tools—now you know how to use them."

---

### Slide 17: Q&A (19:30 - 20:00)

**Visual:** Thank you slide with contact info / GitHub repo

**Script:**
> "I'll share the full demo setup, including the Grafana dashboards, PromQL queries, and mock data generator, on GitHub after this talk. Thank you! Questions?"

**Prepare for Common Questions:**

**Q: "How do you handle cloud provider costs (like network egress)?"**
> A: "Great question. OpenTelemetry can also collect cloud provider billing data via exporters. You'd correlate AWS Cost Explorer data with your Prometheus metrics by matching tags."

**Q: "What if our services don't emit these metrics?"**
> A: "Start with Kubernetes metrics (kube-state-metrics) which give you pod-level CPU/memory. Then instrument apps with OpenTelemetry SDKs for business metrics like request counts."

**Q: "Doesn't this add overhead to the engineering team?"**
> A: "The data collection? No, it's automated via OTel collectors. The analysis? Initially yes, but you automate the actions (HPA, scheduled scaling). Over time, it's a feedback loop that runs itself."

---

## 🎨 Presentation Best Practices

### Visual Design
- **Dark mode Grafana dashboards** look great on projectors
- Use **large fonts** (18pt minimum in Grafana panels)
- **Highlight key numbers** with colored boxes or arrows
- Keep slides **minimal**—let Grafana be the visual centerpiece

### Delivery Tips
- **Speak slowly**—you'll naturally talk faster when nervous
- **Pause after key numbers** to let them sink in
- **Make eye contact**—don't just read the dashboards
- **Use stories**—"We had a service that..." is more engaging than theory
- **Repeat questions** before answering (not everyone hears them)

### Technical Tips
- **Browser in full-screen mode** (F11)
- **Hide browser tabs/bookmarks** for clean look
- **Pre-set time ranges** on dashboards (Last 6 hours works well)
- **Have a backup plan** (screenshots if demo fails)

---

## 🛠️ Demo Troubleshooting (Live)

### If Grafana is slow
> "Let me refresh this dashboard... while it loads, the key point here is..."

### If a query returns no data
> "Looks like we need more data to accumulate here, but I have a screenshot that shows..."

### If you lose internet (for cloud demos)
> "And this is why I run everything locally. Let's switch to the backup screenshots."

---

## 📊 Metrics to Memorize

Have these on a cheat sheet (or memorize them):

- **Typical over-provisioning:** 40-60% of allocated resources are unused
- **Non-prod cost:** Usually 20-30% of total cloud spend
- **Idle resource savings:** 50% reduction via scheduled shutdowns
- **Unit economics variation:** 10-100x difference between most/least efficient services

---

## 🎁 Post-Presentation Follow-Up

1. **Share the GitHub repo** in the conference Slack/Discord
2. **Post slides** on SlideShare or SpeakerDeck
3. **Write a blog post** expanding on the concepts
4. **Offer office hours** for attendees who want to implement this

---

## 📝 Script Summary (One-Pager)

**If you only remember one thing from each section:**

1. **Intro:** Observability tools can cut costs by 30-50%
2. **Rightsizing:** Use P95 metrics to safely reduce over-allocated resources
3. **Idle Resources:** Schedule shutdowns for non-prod to save 50%
4. **Unit Economics:** Measure cost per transaction to find inefficient services
5. **Takeaway:** Start small, tag everything, make cost a first-class metric

---

**Good luck with your presentation! You've got this! 🚀**
