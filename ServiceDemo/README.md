# Kubernetes Service Demo - Interactive Concepts Storage

This demo shows a complete microservices application with a web interface to store and display Kubernetes concepts. It demonstrates NodePort, ClusterIP services, ConfigMaps, and Redis integration.

## Architecture

```
Browser (localhost:30008)
    ↓
NodePort Service (ngnix-svc)
    ↓
Nginx Pod (ngnix-pod) - Reverse Proxy
    ↓
ClusterIP Service (backend-service) - Internal Only
    ↓
Backend Pod (backend-pod) - Flask Web Application
    ↓
ClusterIP Service (redis-service) - Internal Only
    ↓
Redis Pod (redis-pod) - Data Storage
```

## Components

1. **Redis Pod**: In-memory data store for concepts
2. **Redis ClusterIP Service**: Internal-only access to Redis
3. **Backend Pod**: Python Flask web app with form interface
4. **Backend ClusterIP Service**: Internal-only service for backend
5. **Nginx Pod**: Reverse proxy configured to forward requests to backend
6. **ConfigMap**: Nginx configuration for proxying
7. **NodePort Service**: Exposes Nginx to localhost for browser access

## Files

- `redis-pod.yml` - Redis pod definition
- `redis-service.yml` - Redis ClusterIP service
- `backend-pod.yml` - Flask backend pod definition
- `backend-clusterip-service.yml` - Backend ClusterIP service
- `nginx-config.yml` - ConfigMap with Nginx proxy configuration
- `nginx-proxy-pod.yml` - Nginx pod with ConfigMap mounted
- `nginx-nodeport-service.yml` - NodePort service to expose Nginx
- `Dockerfile` - Docker image for Flask application
- `app.py` - Flask application source code

## Deployment Steps

### Step 0: Build the Docker Image
```bash
cd /mnt/d/Workspace/Kubernetes/ServiceDemo
docker build -t k8s-concepts-app:latest .
```

### Step 1: Deploy Redis
```bash
kubectl apply -f redis-pod.yml
kubectl apply -f redis-service.yml
```

### Step 2: Deploy the Backend Application
```bash
kubectl apply -f backend-pod.yml
kubectl apply -f backend-clusterip-service.yml
```

### Step 3: Deploy Nginx Configuration
```bash
kubectl apply -f nginx-config.yml
kubectl apply -f nginx-proxy-pod.yml
```

### Step 4: Expose via NodePort
```bash
kubectl apply -f nginx-nodeport-service.yml
```

### Step 5: Verify Deployment
```bash
# Check pods are running
kubectl get pods

# Check services
kubectl get svc

# Test backend health
kubectl exec ngnix-pod -- curl -s http://backend-service/health
```

## Access the Application

Open your browser and navigate to:
```
http://localhost:30008
```

You will see an interactive web form where you can:
1. Enter a Kubernetes concept name (e.g., Pod, Service, Deployment)
2. Enter a description of the concept
3. Click "Submit Concept" to store it in Redis
4. View all stored concepts below the form

All data is persisted in Redis and retrieved dynamically!

## Quick Deploy All

To deploy everything at once:
```bash
kubectl apply -f .
```

## Cleanup

To remove all resources:
```bash
kubectl delete -f .
```

Or individually:
```bash
kubectl delete pod redis-pod
kubectl delete pod backend-pod
kubectl delete pod ngnix-pod
kubectl delete service redis-service
kubectl delete service backend-service
kubectl delete service ngnix-svc
kubectl delete configmap nginx-config
```

## Key Concepts Demonstrated

1. **Redis**: In-cluster data persistence
2. **ClusterIP Service**: Internal-only communication between pods (backend ↔ redis)
3. **NodePort Service**: External access from localhost to cluster
4. **ConfigMap**: Configuration management for applications
5. **Volume Mounts**: Injecting ConfigMap data into pods
6. **Service Discovery**: Using service names for pod-to-pod communication
7. **Reverse Proxy**: Nginx forwarding requests to backend services
8. **Multi-tier Application**: Frontend (Nginx) → Backend (Flask) → Database (Redis)

## Troubleshooting

### Pod not starting
```bash
kubectl describe pod <pod-name>
```

### Check logs
```bash
kubectl logs ngnix-pod
kubectl logs backend-pod
kubectl logs redis-pod
```

### Test backend directly
```bash
kubectl port-forward pod/backend-pod 5000:5000
# Then visit http://localhost:5000
```

### Test Redis connection
```bash
kubectl exec -it redis-pod -- redis-cli ping
kubectl exec -it redis-pod -- redis-cli LLEN k8s_concepts
```

### Verify service endpoints
```bash
kubectl get endpoints
```

### Check backend health
```bash
kubectl exec ngnix-pod -- curl http://backend-service/health
```
