# Kubernetes Learning Repository

This repository contains Kubernetes configuration files, examples, and learning materials.

## Structure

- **Cluster/** - Cluster management commands and configurations
- **ConfigMap/** - ConfigMap examples and configurations
- **Deployment/** - Deployment definitions and commands
- **Namespace/** - Namespace configurations
- **Pods/** - Pod definitions, examples, and notes
- **Replicaset/** - ReplicaSet configurations
- **Secrets/** - Secret definitions
- **Service/** - Service configurations (NodePort, ClusterIP)
- **ServiceDemo/** - Complete service demonstration with backend app, Redis, and monitoring stack

## ServiceDemo

The ServiceDemo folder contains a full application stack including:
- Python backend application
- Redis cache
- Nginx reverse proxy
- Monitoring stack (Grafana, Loki, Promtail)

See [ServiceDemo/README.md](ServiceDemo/README.md) for more details.

## Usage

These files are meant for learning and testing Kubernetes concepts. Apply configurations using:

```bash
kubectl apply -f <file>.yml
```

## Notes

This is a learning repository containing various Kubernetes examples and configurations.
