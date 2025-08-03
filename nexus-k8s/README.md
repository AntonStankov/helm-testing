# Nexus Repository Manager Kubernetes Deployment

This directory contains Kubernetes manifests for deploying Nexus Repository Manager.

## Files Overview

- `namespace.yaml` - Creates the nexus namespace
- `pvc.yaml` - Persistent Volume Claim for Nexus data storage (50Gi)
- `configmap.yaml` - Configuration for Nexus properties and JVM options
- `secret.yaml` - Secret for admin password (default: admin123)
- `deployment.yaml` - Main Nexus deployment with security context and resource limits
- `service.yaml` - Service exposing Nexus on ports 8081 (UI), 8082 (Docker group), 8083 (Docker hosted)
- `ingress.yaml` - Ingress configuration for external access

## Quick Start

1. Apply all manifests:
```bash
kubectl apply -f .
```

2. Wait for the deployment to be ready:
```bash
kubectl wait --for=condition=available --timeout=300s deployment/nexus -n nexus
```

3. Check the status:
```bash
kubectl get pods -n nexus
kubectl get svc -n nexus
```

## Accessing Nexus

- **Web UI**: http://nexus.local (if using ingress) or port-forward:
  ```bash
  kubectl port-forward svc/nexus-service 8081:8081 -n nexus
  ```
  Then access http://localhost:8081

- **Default credentials**: admin / admin123 (change after first login)

## Configuration

### Storage
- Default storage request: 50Gi
- Storage class: standard (modify in `pvc.yaml` if needed)

### Resources
- CPU: 500m request, 2000m limit
- Memory: 2Gi request, 4Gi limit
- JVM heap: 2Gi

### Ports
- 8081: Nexus web UI and REST API
- 8082: Docker group repository
- 8083: Docker hosted repository

### Ingress
- Main UI: nexus.local
- Docker registry: docker.nexus.local

Update `/etc/hosts` or your DNS to point these domains to your ingress controller.

## Customization

1. **Change storage size**: Edit `pvc.yaml`
2. **Modify resource limits**: Edit `deployment.yaml`
3. **Update JVM settings**: Edit `configmap.yaml`
4. **Change ingress hosts**: Edit `ingress.yaml`
5. **Update admin password**: Edit `secret.yaml` (base64 encoded)

## Security Notes

- Nexus runs as user 997 for security
- Default password should be changed after deployment
- Consider using TLS for production deployments
- Review and adjust resource limits based on your needs

## Troubleshooting

View logs:
```bash
kubectl logs -f deployment/nexus -n nexus
```

Check events:
```bash
kubectl get events -n nexus --sort-by='.lastTimestamp'
```

Exec into pod:
```bash
kubectl exec -it deployment/nexus -n nexus -- /bin/bash
```
