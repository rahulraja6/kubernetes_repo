# Quick Deployment Guide

## What's Running

This demo creates an interactive web application where you can:
- Enter Kubernetes concepts and descriptions
- Store them in Redis
- View all stored concepts
- Access everything through your browser at http://localhost:30008

## Current Status

All components are deployed and running:
- ✅ Redis Pod (data storage)
- ✅ Redis ClusterIP Service (internal access)
- ✅ Backend Pod (Flask web app)
- ✅ Backend ClusterIP Service (internal access)
- ✅ Nginx Pod (reverse proxy)
- ✅ Nginx NodePort Service (external access on port 30008)

## Access the Application

Open your browser: **http://localhost:30008**

## Quick Commands

```bash
# View all pods
kubectl get pods

# View all services
kubectl get svc

# Check backend logs
kubectl logs backend-pod

# Check redis data
kubectl exec -it redis-pod -- redis-cli LLEN k8s_concepts

# Delete everything
kubectl delete -f /mnt/d/Workspace/Kubernetes/ServiceDemo/
```

## How It Works

1. You access http://localhost:30008 in your browser
2. Request goes to NodePort Service (ngnix-svc)
3. Forwarded to Nginx Pod
4. Nginx proxies to Backend Service (ClusterIP)
5. Backend Flask app handles the request
6. Flask app reads/writes to Redis via Redis Service (ClusterIP)
7. Response flows back through the chain

## Try It Out!

1. Open http://localhost:30008
2. Enter a concept like "Pod" with description "Smallest deployable unit in Kubernetes"
3. Click Submit
4. See your concept displayed below the form
5. Add more concepts!

All data persists in Redis until you delete the pod.
