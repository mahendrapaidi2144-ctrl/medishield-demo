# MediShield local demo (Docker Compose)

Health insurance claims portal: a patient uploads a doctor-visit report and the AI reviewer gives a verdict.

## Run
docker compose up --build

| What | URL |
|---|---|
| Patient portal | http://localhost:8080 |
| API docs (Swagger) | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 (query: medishield_claims_total) |
| Grafana | http://localhost:3000 (admin / admin) |

## Demo walkthrough (5 min)
1. Open the portal, upload samples/report_approved.txt -> APPROVED.
2. Upload samples/report_rejected.txt -> REJECTED.
3. Upload samples/report_manual.txt -> MANUAL_REVIEW.
4. Open Prometheus, query medishield_claims_total, show claims counted by verdict.
5. Open Grafana, Explore -> Prometheus -> same query as a chart.

## How this grows in the 3-day project
- The rule engine becomes a real LLM call: AWS Bedrock, Azure OpenAI or GCP Vertex AI.
- Docker Compose becomes Kubernetes (EKS, AKS, GKE) built with Terraform, deployed with Helm.
- GitHub Actions adds SonarQube, Trivy scans and an SBOM on every push.
- Secrets move to Sealed Secrets; alerts go to Slack.
