# Flask App — Kubernetes Deployment - Yuvraj Singh

## Project details:
This is a Flask application containerized and deployed to Kubernetes cluster via a GitLab CI pipeline locally. Docker Desktop is running a Kubernetes cluster(kubeadm 1.32.2). This solution can help developer to build, test and run a flask application locally before creating a Merge request for a real Giltab service. The pipeline has build, security, deploy, test and report stage. I have pinned old python version for flask application so that pipeline can show critical vulnerabilities in the security scan report. Ideally, pipeline should fail if there are critical vulnerabilities but I have allowed pipeline to pass the check just for demostration purpose.

## Prerequisites

- Docker Desktop with Kubernetes enabled
- `kubectl` configured (`~/.kube/config`)
- `gitlab-ci-local`: I am using this tool for local pipeline execution
- Node.js and npm to configure `gitlab-ci-local` tool
- update `KUBECONFIG` variable in .gitlab-ci-local-variables.yml file with the path where kubeconfig certificates is kept. It is required for pipelines to communicate with the K8 cluster.


## Project Structure

```
.
├── app.py                          # Flask application
├── requirements.txt                # Pinned Python dependencies
├── Dockerfile                      # Container image definition
├── kubernetes/
│   ├── namespace.yaml              # K8s namespace (flask-app)
│   ├── deployment.yaml             # K8s deployment (2 replicas)
│   └── service.yaml                # K8s NodePort service
├── .gitlab-ci.yml                  # CI pipeline configuration
├── .gitlab-ci-local-variables.yml  # Local variables for gitlab-ci-local
└── README.md
```

---

## Application

The Flask app exposes the following endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Randomly redirects to `/sergei` or `/raditya` |
| `/sergei` | GET | Returns "Sergei Fixed It!" |
| `/raditya` | GET | Returns "Raditya Is Super man!" |
| `/health` | GET | Returns `{"status": "healthy"}` — exempt from rate limiting |
| `*` | GET | Returns `{"error": "page not found", "status": 404}` for unknown routes |

### Rate Limiting

All endpoints except `/health` are rate limited to **3 requests per minute** per IP address. Exceeding the limit returns HTTP 429:

```json
{"error": "rate limit exceeded"}
```


## CI Pipeline

The pipeline has five stages:

| Stage | Job | Description |
|-------|-----|-------------|
| build | `build_image` | Builds Docker image, saves as artifact locally |
| security | `trivy_scan` | Scans image for HIGH/CRITICAL CVEs |
| security | `bandit_sast` | Static analysis of Python code |
| security | `lint_python` | Checks Python code formatting (flake8) |
| security | `lint_yaml` | Validates YAML files (yamllint) |
| deploy | `deploy_to_k8s` | Applies K8s manifests and waits for rollout on local K8 cluster |
| test | `test_deployment` | Verifies pods, cluster, and nodes are healthy |
| report | `security_report` | Prints full security findings summary |

![alt text](image.png)


### Running pipeline locally with gitlab-ci-local

Install `gitlab-ci-local`:

```bash
npm install -g gitlab-ci-local
```

set up an alias in the .bashrc file:

```bash
alias gcl='gitlab-ci-local --volume /var/run/docker.sock:/var/run/docker.sock --json-schema-validation=false'
```
run pipeline:
```bash
cd <root of the flask-app project folder>
gcl
```

---

## Observability

- `/health` endpoint returns `{"status": "healthy"}` with HTTP 200
- Kubernetes **liveness probe** hits `/health` every 10s — restarts unhealthy pods
- Kubernetes **readiness probe** hits `/health` every 5s — removes unready pods from service traffic
- Pods are automatically restarted if health checks fail
- Application logs have easy readable and structural format
- health checks logs are masked to reduce noise in the logs
- logs capture rate limit and page not found status

---

## Security

### Application
- Rate limiting — max 3 requests per minute per IP
- `/health` exempt from rate limiting to prevent K8s probe failures
- Custom 404 and 429 error handlers

### Container
- Non-root user (`appuser`) inside the container
- Pinned base image: `python:3.12.10-slim` (It has vulnerabilites and security stage of the pipeline should report that)
- Pinned dependencies: `Flask==3.1.3`, `Flask-Limiter==4.1.1`
- No cache in pip install (`--no-cache-dir`)

### Kubernetes
- `runAsNonRoot: true` enforced at pod level
- `readOnlyRootFilesystem: true`
- `allowPrivilegeEscalation: false`
- Resource limits: CPU 250m, memory 256Mi
- Resource requests: CPU 100m, memory 128Mi

### CI Pipeline
- **trivy_scan** — scans Docker image for HIGH/CRITICAL CVEs
- **bandit_scan** — static security analysis of Python code
- **secret_detection** - check if there is any secret/passowrd passed
- **lint_python** — Python code style and formatting
- **lint_yml** — YAML file validation
- Full security report printed at end of every pipeline run

## Trade-offs ##
- **Image Pulling**: images are kept locally and not pushed to any container registory. But that will be not the case when we build on a real pipeline
- **Flask build in development server**: for local setup, I have used the development server of flask.
- **Security Scanning** - Ideally, pipeline should fail if there are critical finding during scanning, but I let pipeline to pass the stage as this pipeline is for a demontration purpose.
- **K8s NodePort**- I have used nodeport to access the flask app endpoint, ideally, there should be an ingress controller used to intract with the app
- **TLS verification**: I am using Docker Desktop to run the kubernetes and that is using a self signed certificate hence I have desabled the TLS verification.

