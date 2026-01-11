# Grafana Monitoring Setup

## Overview

The monitoring stack consists of three components:
- **Loki**: Log aggregation system that stores logs
- **Promtail**: Agent that collects logs from all pods and sends to Loki
- **Grafana**: Visualization dashboard to query and view logs

## Access Grafana

Open your browser: **http://localhost:30009**

**Login Credentials:**
- Username: `admin`
- Password: `admin`

**Note:** The Grafana/Loki setup may take time to start collecting logs properly in Docker Desktop. For immediate log viewing, use the kubectl commands below.

## Quick Log Viewing (Recommended)

The fastest way to view logs is using kubectl directly:

```bash
# View backend logs (live tail)
kubectl logs -f backend-pod

# View last 50 lines
kubectl logs backend-pod --tail=50

# View HTTP requests
kubectl logs backend-pod | grep "GET\|POST"

# View Nginx logs
kubectl logs ngnix-pod --tail=20

# View Redis logs
kubectl logs redis-pod

# View all pods logs
kubectl logs -l 'app in (backend, redis)' --all-containers=true
```

## Architecture

```
All Pods (logs)
    ↓
Promtail (DaemonSet - collects logs)
    ↓
Loki (log storage & indexing)
    ↓
Grafana (visualization)
    ↓
Browser (localhost:30009)
```

## View Logs in Grafana

### Step 1: Access Grafana
Open http://localhost:30009 and login with admin/admin

### Step 2: Go to Explore
- Click the compass icon (🧭) on the left sidebar
- Or go to Menu → Explore

### Step 3: Query Logs

**View all logs:**
```logql
{}
```

**View logs from backend pod:**
```logql
{container_name=~".*backend-pod.*"}
```

**View logs from Redis:**
```logql
{container_name=~".*redis-pod.*"}
```

**View logs from Nginx:**
```logql
{container_name=~".*ngnix-pod.*"}
```

**View logs from Grafana:**
```logql
{container_name=~".*grafana.*"}
```

**Search for specific text in all logs:**
```logql
{} |= "GET"
```

**View HTTP requests to Flask:**
```logql
{container_name=~".*backend-pod.*"} |= "GET" or "POST"
```

**View only errors:**
```logql
{} |~ "error|ERROR|Error"
```

### Step 4: Filter by Time
- Use the time picker in the top-right corner
- Select last 5 minutes, 15 minutes, 1 hour, etc.

### Step 5: Live Tail
- Click the "Live" button in the top-right
- Logs will stream in real-time as they occur

## LogQL Query Examples

### Basic Queries
```logql
# All logs from default namespace
{namespace="default"}

# Logs from specific app
{app="backend"}

# Logs from specific container
{container="nginx"}
```

### Filtering
```logql
# Contains specific text
{pod="backend-pod"} |= "Flask"

# Does not contain text
{pod="backend-pod"} != "DEBUG"

# Regex match
{namespace="default"} |~ "error|warning"

# Regex does not match
{namespace="default"} !~ "debug|info"
```

### Combining Filters
```logql
# Multiple conditions
{namespace="default", app="backend"} |= "POST" |~ "200|201"
```

## Creating Dashboards

### Quick Dashboard Setup

1. Click "+" → "Dashboard"
2. Click "Add visualization"
3. Select "Loki" as datasource
4. Enter LogQL query:
   ```logql
   rate({namespace="default"} [5m])
   ```
5. Click "Apply"
6. Save dashboard

### Useful Dashboard Panels

**1. Log Rate by Pod**
```logql
sum by (pod) (rate({namespace="default"} [1m]))
```

**2. Error Count**
```logql
sum(rate({namespace="default"} |~ "error|ERROR" [5m]))
```

**3. HTTP Request Count**
```logql
sum(rate({pod="backend-pod"} |= "GET" or "POST" [1m]))
```

## Viewing Application Logs

### Watch Backend Flask App Logs
```logql
{pod="backend-pod"} |= "Running on"
```

### Watch HTTP Requests
```logql
{pod="backend-pod"} |= "GET / " or "POST / "
```

### Watch Nginx Access Logs
```logql
{pod="ngnix-pod"} != "nginx: "
```

### Watch Redis Operations
```logql
{pod="redis-pod"}
```

## Testing the Setup

### Generate Some Logs
1. Visit http://localhost:30008
2. Submit a few Kubernetes concepts
3. Refresh the page a few times
4. Go to Grafana and query:
   ```logql
   {pod="backend-pod"} |= "GET" or "POST"
   ```

You should see all the HTTP requests!

## Troubleshooting

### Check Loki is running
```bash
kubectl get pods | grep loki
kubectl logs loki
```

### Check Promtail is collecting logs
```bash
kubectl get pods | grep promtail
kubectl logs promtail-xxxxx
```

### Check Grafana is running
```bash
kubectl get pods | grep grafana
kubectl logs grafana
```

### Verify Loki datasource
In Grafana:
1. Go to Configuration → Data Sources
2. Click "Loki"
3. Click "Test" button
4. Should show "Data source is working"

### Query Loki directly
```bash
kubectl port-forward pod/loki 3100:3100
# In another terminal:
curl -G -s "http://localhost:3100/loki/api/v1/query" --data-urlencode 'query={namespace="default"}' | jq
```

## Deployed Resources

```bash
# View all monitoring resources
kubectl get all -l 'app in (loki, promtail, grafana)'

# View monitoring services
kubectl get svc | grep -E 'loki|grafana'

# View monitoring configmaps
kubectl get cm | grep -E 'loki|promtail|grafana'
```

## Cleanup Monitoring Stack

```bash
cd /mnt/d/Workspace/Kubernetes/ServiceDemo/monitoring
kubectl delete -f .
```

## Next Steps

1. Create custom dashboards for your application
2. Set up alerts for errors or high request rates
3. Explore advanced LogQL queries
4. Add more visualization panels
5. Export and save dashboard configurations
