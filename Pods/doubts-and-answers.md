# Doubts and Answers — Pods and kubectl

## Q1. With `kubectl run`, can some versions create a Deployment instead of a Pod?
Yes, historically. Older kubectl supported generators based on `--restart`:
- `--restart=Always` → Deployment
- `--restart=OnFailure` → Job
- `--restart=Never` → Pod

Modern kubectl (≈1.18+) is Pod-focused; use explicit commands for controllers.
- Pod: `kubectl run nginx --image=nginx:alpine --restart=Never`
- Deployment: `kubectl create deployment web --image=nginx:alpine`

Verify what will be created first:
```powershell
kubectl run nginx --image=nginx:alpine --dry-run=client -o yaml | Select-String '^kind'
```

## Q2. What does `--restart=Never` mean?
It sets `spec.restartPolicy: Never`, ensuring a standalone Pod (not a Deployment). Without this, older versions could generate a controller; being explicit avoids surprises.

## Q3. How do I add multiple env vars and labels at creation time?
- Multiple env vars: repeat `--env` flags.
```powershell
kubectl run api --image=nginx --env "APP_ENV=prod" --env "LOG_LEVEL=debug" --restart=Never
```
- Multiple labels: use `--labels "k=v,k2=v2"`.
```powershell
kubectl run labeled --image=nginx --labels "env=dev,tier=frontend" --restart=Never
```

## Q4. Why do I get `unknown flag: --name` with `kubectl expose`?
`kubectl expose` takes the Service name as an argument, not `--name`.
```powershell
kubectl expose pod redis --port=6379 redis-service --dry-run=client -o yaml
kubectl expose pod nginx --port=80 nginx-service --type=NodePort --dry-run=client -o yaml
```

## Q5. How do I generate a Pod YAML file using dry-run and save it?
Use `--dry-run=client -o yaml` and redirect to a file.
```powershell
kubectl run nginx --image=nginx:alpine --restart=Never --dry-run=client -o yaml > .\nginx-pod.yml
kubectl apply -f .\nginx-pod.yml
```

## Q6. Label tips (after creation)
Add/overwrite/remove and bulk-label by selector; verify labels easily.
```powershell
kubectl label pod <pod> env=dev
kubectl label pod <pod> env=prod --overwrite
kubectl label pod <pod> env-
kubectl label pods -l app=nginx tier=frontend --overwrite
kubectl get pods --show-labels
```

## Q7. Quick logs/exec reminders
- Multi-container: use `-c <container>` for logs/exec.
- Minimal images often lack bash; use `sh`.
```powershell
kubectl logs <pod> -c <container>
kubectl exec -it <pod> -c <container> -- sh
```
