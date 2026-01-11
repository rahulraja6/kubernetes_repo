# Kubernetes Pods — CKAD-Focused Notes

A practical, exam-oriented guide to Pods: concepts, patterns, commands, and common tasks you’ll meet in CKAD.

## What is a Pod?
- Smallest deployable unit in Kubernetes; wraps one or more containers that share:
  - Network namespace (same IP/ports/localhost)
  - Storage volumes
  - Lifecycle (scheduled and terminated together)
- Usually 1 container per Pod; multi-container Pods exist for tight coupling or helper patterns.

## Pod vs. Deployment/ReplicaSet
- Pod: single instance, not self-healing if deleted (unless a controller manages it).
- ReplicaSet: ensures N identical Pods.
- Deployment: declarative rollout/rollback for ReplicaSets.
- DaemonSet: 1 Pod per node (e.g., logging/monitoring agents).

## Pod Spec essentials (quick map)
- metadata: name, labels, annotations
- spec:
  - containers[]: name, image, command/args, ports, env, envFrom, resources, volumeMounts, probes, lifecycle hooks
  - initContainers[]: run to completion before app containers
  - restartPolicy: Always|OnFailure|Never (for Pods; Deployments use Always)
  - volumes[]: emptyDir, configMap, secret, projected, persistentVolumeClaim, hostPath, downwardAPI, etc.
  - nodeSelector/affinity/tolerations, serviceAccountName, securityContext, imagePullSecrets, dnsPolicy, hostNetwork, topologySpreadConstraints

## Lifecycle & Restart
- Phases: Pending → Running → Succeeded/Failed
- Container restart triggers: probe failures, exit codes, OOMKills, node issues.
- restartPolicy applies per Pod: Always (default under controllers), OnFailure, Never.
- Graceful termination: SIGTERM, preStop hook runs, terminationGracePeriodSeconds (default 30s), then SIGKILL.

## Probes and Hooks
- Liveness probe: is container healthy? Restart if failing.
- Readiness probe: is container ready to receive traffic? Removes/returns Pod to Service Endpoints.
- Startup probe: gate liveness/readiness until app has started (good for slow boots).
- Handlers: httpGet, tcpSocket, exec; with initialDelaySeconds, periodSeconds, timeoutSeconds, failureThreshold, successThreshold.
- Lifecycle hooks: postStart, preStop (exec/httpGet).

Example probes:
```yaml
livenessProbe:
  httpGet: { path: /healthz, port: 8080 }
  initialDelaySeconds: 10
  periodSeconds: 5
readinessProbe:
  tcpSocket: { port: 5432 }
  initialDelaySeconds: 5
startupProbe:
  exec: { command: ["/bin/sh", "-c", "test -f /tmp/ready"] }
  failureThreshold: 30
  periodSeconds: 5
```

## Multi-Container Pod Patterns
- Sidecar: helper (e.g., log shipper, proxy, watcher) alongside main container.
- Ambassador: proxy to external service.
- Adapter: transform/normalize output to a standard interface.
- Communicate via localhost and shared volumes.

## Init Containers
- Run sequentially before app containers; must succeed for Pod to proceed.
- Typical uses: wait for dependency, migrate DB, fetch config/artifacts.

```yaml
initContainers:
- name: wait-db
  image: busybox:1.36
  command: ["sh", "-c", "until nc -z db 5432; do sleep 1; done"]
```

## Configuration: Env, ConfigMaps, Secrets
- env: list of key/value or valueFrom.
- envFrom: bulk import of keys from ConfigMap/Secret as env vars.
- ConfigMap/Secret volumes expose files; env values expose strings.

```yaml
env:
- name: APP_ENV
  value: production
- name: ENABLE_DEBUG
  valueFrom:
    configMapKeyRef:
      name: app-config
      key: ENABLE_DEBUG
- name: DB_PASSWORD
  valueFrom:
    secretKeyRef:
      name: db-secret
      key: password
envFrom:
- configMapRef: { name: app-config }
- secretRef: { name: db-secret }
```

## Volumes (common types)
- emptyDir: scratch space, tied to Pod lifecycle; can be medium: Memory.
- hostPath: mounts a node path (use sparingly; node-coupling).
- configMap/secret: project key/value as files; support defaultMode and items[].
- persistentVolumeClaim: bind PVC for durable storage.
- projected: combine multiple sources (configMap, secret, downwardAPI, serviceAccountToken).

```yaml
volumes:
- name: data
  emptyDir: {}
- name: cfg
  configMap: { name: app-config }
- name: creds
  secret: { secretName: db-secret }
- name: pvc
  persistentVolumeClaim: { claimName: data-pvc }
```

## Resources & QoS
- requests: scheduler placement guarantee; limits: runtime cap.
- QoS classes: Guaranteed (limits=requests for all), Burstable (default when any requests set), BestEffort (no requests/limits).
- OOMKills likely on exceeding limits; node pressure evicts BestEffort first.

```yaml
resources:
  requests: { cpu: "100m", memory: "128Mi" }
  limits:   { cpu: "500m", memory: "256Mi" }
```

## Security Basics
- Pod securityContext: fsGroup, runAsUser/runAsGroup, runAsNonRoot, seccompProfile, supplementalGroups.
- Container securityContext: capabilities add/drop, readOnlyRootFilesystem, privileged.
- ServiceAccount: serviceAccountName for in-cluster auth.
- Pod Security Admission (restricted/baseline/privileged) may reject disallowed fields.

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  fsGroup: 2000
```

## Scheduling Controls
- nodeSelector: simple exact-match labels.
- nodeAffinity/podAffinity/podAntiAffinity: advanced placement rules (requiredDuringSchedulingIgnoredDuringExecution and preferred...).
- tolerations: let Pods be scheduled on tainted nodes.
- topologySpreadConstraints: balance Pods across zones/nodes.

```yaml
nodeSelector:
  disktype: ssd

tolerations:
- key: "dedicated"
  operator: "Equal"
  value: "batch"
  effect: "NoSchedule"
```

## Networking in Pods
- Each Pod gets a unique IP in the cluster; containers share it.
- Container ports are informational. Expose via Service or port-forward.
- hostNetwork: true gives Pod the node’s network namespace (port conflicts apply).

## Common kubectl (CKAD-style) commands
- Create Pod quickly (imperative):
```powershell
kubectl run mypod --image=nginx:alpine
kubectl run redis --image=redis:alpine --labels "tier=db"
```
- Generate YAML without creating:
```powershell
kubectl run api --image=nginx --dry-run=client -o yaml > pod.yml
```
- Apply/Update from file:
```powershell
kubectl apply -f pod.yml
```
- Introspect & debug:
```powershell
kubectl get pods -o wide
kubectl describe pod mypod
kubectl logs mypod
kubectl logs deploy/mydeploy -c sidecar
kubectl exec -it mypod -- sh
kubectl port-forward pod/mypod 8080:80
```
- Set env/resources quickly:
```powershell
kubectl set env deployment/web ENABLE_DEBUG=true
kubectl set resources deployment/web --limits=cpu=500m,memory=256Mi --requests=cpu=100m,memory=128Mi
```
- Labels and selectors:
```powershell
kubectl label pod mypod env=dev --overwrite
kubectl get pods -l env=dev
```
- Ephemeral container for debugging (if enabled):
```powershell
kubectl debug pod/mypod -it --image=busybox --target=<container-name>
```

## YAML Snippets You’ll Recreate Often
- Multi-container with shared volume:
```yaml
spec:
  volumes:
  - name: shared
    emptyDir: {}
  containers:
  - name: app
    image: nginx
    volumeMounts: [{ name: shared, mountPath: /var/www/html }]
  - name: sidecar
    image: busybox
    command: ["sh", "-c", "while true; do date >> /shared/ticks; sleep 5; done"]
    volumeMounts: [{ name: shared, mountPath: /shared }]
```
- Init container waits for service:
```yaml
spec:
  initContainers:
  - name: wait
    image: busybox
    command: ["sh", "-c", "until nslookup db; do sleep 2; done"]
```
- Mount ConfigMap and Secret as files:
```yaml
spec:
  volumes:
  - name: cm
    configMap: { name: app-config }
  - name: sec
    secret: { secretName: app-secret }
  containers:
  - name: app
    image: nginx
    volumeMounts:
    - { name: cm, mountPath: /etc/app/config }
    - { name: sec, mountPath: /etc/app/secret, readOnly: true }
```

## Troubleshooting Checklist (fast path)
- kubectl get pods -o wide; check STATUS, AGE, RESTARTS.
- kubectl describe pod <name>; read Events bottom-up.
- kubectl logs <name> [-c container]; check for crash loops.
- Probe failures? Increase initialDelay or fix endpoints.
- Image pull issues? Check imagePullSecrets, registry access, imagePullPolicy.
- Scheduling? Check node taints, resource requests, affinity, PDBs.

## Common CKAD Tasks (answers outline)
- Create Pod with env from ConfigMap and a Secret: use envFrom and env/secretKeyRef.
- Add readiness and liveness probes: httpGet/tcpSocket/exec with sensible timings.
- Convert imperative to declarative: use --dry-run=client -o yaml > file, then apply.
- Multi-container Pod with shared volume: emptyDir + volumeMounts.
- Resource constraints and QoS tuning: requests/limits and check status for QoS.
- Schedule onto specific nodes: nodeSelector or nodeAffinity.
- Tolerate taints: add tolerations matching taints.
- Debug crashlooping Pod: logs/describe, run with sleep, or add startupProbe.

## Quick Q&A Prep
- Q: Difference between liveness and readiness? A: Liveness restarts container on failure; readiness gates traffic.
- Q: How do initContainers affect Pod startup? A: They must complete successfully before app containers start.
- Q: How to pass all keys from a ConfigMap as env? A: envFrom.configMapRef.
- Q: How to share data between containers in a Pod? A: emptyDir volume mounted into both.
- Q: How to force a new image pull? A: imagePullPolicy: Always or change image tag.
- Q: How to ensure non-root? A: securityContext.runAsNonRoot: true (and set runAsUser).
- Q: Spread Pods across zones? A: topologySpreadConstraints or podAntiAffinity.

---
Use this as a quick-reference. Practice building minimal YAML fast, and verify with kubectl describe and logs.
