from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "Preet_Arora_DevSecOps_Task_Manager_Final_Report.pdf"
TMP = ROOT / "tmp" / "pdfs"
OUT.parent.mkdir(parents=True, exist_ok=True)

PAGE_W, PAGE_H = A4
L, R, TOP, BOTTOM = 48, 48, 60, 50
BLUE = colors.HexColor("#1e5799")
PALE = colors.HexColor("#eaf2fa")
GREY = colors.HexColor("#52657a")

SCREENS = Path("/var/folders/tf/1f9pqqts5kdbzqyd9x7ml2jc0000gn/T/TemporaryItems")
images = {
    "build": SCREENS / "NSIRD_screencaptureui_JXFL1R/Screenshot 2026-11-30 at 12.22.03\u202fPM.png",
    "docker": SCREENS / "NSIRD_screencaptureui_2nPeIM/Screenshot 2026-11-30 at 12.22.32\u202fPM.png",
    "health": SCREENS / "NSIRD_screencaptureui_tX4iXU/Screenshot 2026-11-30 at 12.27.44\u202fPM.png",
    "metrics": SCREENS / "NSIRD_screencaptureui_1sIGFE/Screenshot 2026-11-30 at 12.27.57\u202fPM.png",
    "tests": SCREENS / "NSIRD_screencaptureui_82At3P/Screenshot 2026-11-30 at 12.33.15\u202fPM.png",
    "helm": SCREENS / "NSIRD_screencaptureui_67lUOB/Screenshot 2026-11-30 at 12.47.23\u202fPM.png",
    "resources": SCREENS / "NSIRD_screencaptureui_KLEPnU/Screenshot 2026-11-30 at 12.51.32\u202fPM.png",
    "forward": SCREENS / "NSIRD_screencaptureui_ynsFPa/Screenshot 2026-11-30 at 12.52.01\u202fPM.png",
    "history": SCREENS / "NSIRD_screencaptureui_sulNPs/Screenshot 2026-11-30 at 12.54.10\u202fPM.png",
    "app": TMP / "task-manager-ui-redacted.png",
}
LOGO = TMP / "kmu-logo.png"

styles = getSampleStyleSheet()
body = ParagraphStyle("body", parent=styles["BodyText"], fontName="Times-Roman", fontSize=10.2, leading=14, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=8.5, leading=10.5)
heading = ParagraphStyle("heading", parent=styles["Heading1"], fontName="Times-Bold", fontSize=16, leading=20, textColor=colors.black, spaceAfter=10)
subhead = ParagraphStyle("subhead", parent=styles["Heading2"], fontName="Times-Bold", fontSize=11.5, leading=14, textColor=colors.black, spaceAfter=5)
caption = ParagraphStyle("caption", parent=body, alignment=TA_CENTER, fontName="Times-Italic", fontSize=8, leading=9.5, textColor=GREY)
toc = ParagraphStyle("toc", parent=body, fontSize=9.4, leading=15)

def draw_footer(c, page):
    c.setStrokeColor(colors.HexColor("#b9c7d5"))
    c.line(L, 34, PAGE_W - R, 34)
    c.setFillColor(GREY)
    c.setFont("Times-Roman", 8)
    c.drawString(L, 21, "DevSecOps Task Manager | Preet Arora | 2301010118")
    c.drawRightString(PAGE_W - R, 21, f"Page {page}")

def draw_header(c, title, page):
    c.setFillColor(BLUE)
    c.setFont("Times-Bold", 9)
    c.drawString(L, PAGE_H - 34, "DEVOPS AND AUTOMATION LAB | ENSP461")
    c.setStrokeColor(colors.HexColor("#b9c7d5"))
    c.line(L, PAGE_H - 40, PAGE_W - R, PAGE_H - 40)
    c.setFillColor(colors.black)
    c.setFont("Times-Bold", 16)
    c.drawString(L, PAGE_H - 72, title)
    draw_footer(c, page)
    return PAGE_H - 92

def para(c, text, x, y, width, style=body):
    p = Paragraph(text, style)
    w, h = p.wrap(width, y - BOTTOM)
    p.drawOn(c, x, y - h)
    return y - h - 6

def bullet(c, text, x, y, width):
    return para(c, "&bull; " + text, x, y, width, body)

def add_table(c, data, x, y, widths, font=8.5):
    prepared = [[Paragraph(str(v), small) for v in row] for row in data]
    t = Table(prepared, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE), ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"), ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#aebdca")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    w, h = t.wrap(sum(widths), y - BOTTOM)
    t.drawOn(c, x, y - h)
    return y - h - 10

def add_image(c, key, y, caption_text, max_h=250):
    path = images[key]
    if not path.exists():
        return para(c, "Evidence image unavailable.", L, y, PAGE_W - L - R, body)
    w, h = ImageReader(str(path)).getSize()
    max_w = PAGE_W - L - R
    scale = min(max_w / w, max_h / h)
    iw, ih = w * scale, h * scale
    x = (PAGE_W - iw) / 2
    c.drawImage(str(path), x, y - ih, width=iw, height=ih, preserveAspectRatio=True, mask="auto")
    return para(c, caption_text, L, y - ih - 4, PAGE_W - L - R, caption)

def section(c, title, page):
    return draw_header(c, title, page)

c = canvas.Canvas(str(OUT), pagesize=A4, title="DevSecOps Task Manager - Project Report", author="Preet Arora")
c.setTitle("DevSecOps Task Manager - Project Report")
c.setAuthor("Preet Arora")

# 1. Cover
c.setFont("Times-Roman", 24)
c.drawCentredString(PAGE_W/2, 730, "KR MANGALAM UNIVERSITY")
if LOGO.exists(): c.drawImage(str(LOGO), PAGE_W/2-43, 585, width=86, height=86, preserveAspectRatio=True, mask="auto")
c.setFillColor(BLUE); c.setFont("Times-Roman", 18); c.drawCentredString(PAGE_W/2, 535, "DevOps and Automation Lab")
c.setFillColor(colors.black); c.setFont("Times-Roman", 17); c.drawCentredString(PAGE_W/2, 495, "ENSP461")
c.drawCentredString(PAGE_W/2, 450, "Project")
c.setFont("Times-Roman", 22); c.drawCentredString(PAGE_W/2, 412, "DevSecOps Task Manager")
c.setFont("Times-Roman", 17); c.drawCentredString(PAGE_W/2, 340, "Submitted to")
c.drawCentredString(PAGE_W/2, 310, "Mr Tushar")
c.drawCentredString(PAGE_W/2, 245, "Submitted by")
c.drawCentredString(PAGE_W/2, 215, "Preet Arora | 2301010118")
c.drawCentredString(PAGE_W/2, 95, "B.Tech CSE AI/ML - (A)")
draw_footer(c, 1); c.showPage()

# 2. Contents
y = section(c, "INDEX", 2)
index = [["Sr. No.", "Section", "Page No."], ["1", "Problem Statement and Objectives", "3"], ["2", "Requirements and Scope", "4"], ["3", "Technology Stack", "5"], ["4", "DevSecOps Architecture", "6"], ["5", "Build, Test and Quality Validation", "7"], ["6", "Docker Containerization", "8"], ["7", "Application Health, Metrics and UI", "9"], ["8", "Kubernetes Deployment", "10"], ["9", "Kubernetes Resources", "11"], ["10", "Rollout and Rollback Traceability", "12"], ["11", "Infrastructure as Code", "13"], ["12", "GitOps and Continuous Delivery", "14"], ["13", "Canary Delivery Strategy", "15"], ["14", "Monitoring and Centralized Logging", "16"], ["15", "Security Controls", "17"], ["16", "Results, Challenges, Future Scope and Conclusion", "18-19"]]
add_table(c, index, L, y, [55, 365, 75]); c.showPage()

# 3
y = section(c, "1. Problem Statement and Objectives", 3)
y = para(c, "A task management system needs a dependable way to move code from development to a running environment while preserving quality, security, observability, and release traceability. The DevSecOps Task Manager project addresses this through a TypeScript web application and reproducible deployment assets.", L, y, PAGE_W-L-R)
y = para(c, "<b>Project objective:</b> implement a local-first task manager and demonstrate the core DevSecOps workflow from source validation to a deployed Kubernetes service.", L, y, PAGE_W-L-R)
y = para(c, "Objectives", L, y, PAGE_W-L-R, subhead)
for text in ["Provide user registration/login and task CRUD functionality with SQLite persistence.", "Automate linting, type checking, API testing and production compilation.", "Build a hardened Docker image and run the application through Docker Compose.", "Deploy stable and canary workloads to Minikube using Helm, with health probes and persistent storage.", "Expose health and Prometheus-compatible metrics, and include configurations for security, monitoring, logging, IaC and GitOps."]:
    y = bullet(c, text, L+10, y, PAGE_W-L-R-10)
y = para(c, "<b>Problem solved:</b> instead of relying on manual deployment steps, the repository keeps deployment definitions, operational controls, and validation commands alongside the application source.", L, y-6, PAGE_W-L-R); c.showPage()

# 4
y = section(c, "2. Requirements and Scope", 4)
y = para(c, "The report focuses on evidence collected from the local workstation and Minikube environment. Hosted services are represented by reproducible project configuration, but are not represented as completed hosted runs unless a corresponding screenshot exists.", L, y, PAGE_W-L-R)
requirements = [["Category", "Requirement / implementation"], ["Functional", "Create account, log in, add task, change task status, delete task, REST endpoints and validation errors."], ["Quality", "npm lint, TypeScript compilation, API tests and production build."], ["Packaging", "Multi-stage Dockerfile, Docker Compose configuration and a non-root numeric runtime user."], ["Kubernetes", "Helm chart, stable and canary Deployments, Service, ConfigMap, Secret, PVC, probes and rollout history."], ["Operational", "Health endpoint, Prometheus-format metrics, resource requests/limits and persistent task database."], ["Security", "Non-root runtime, dropped capabilities, RuntimeDefault seccomp, RBAC and secret separation."]]
y = add_table(c, requirements, L, y, [115, 380])
y = para(c, "<b>Scope boundary:</b> GitHub-hosted CI/CD, container registry publishing, live Argo CD synchronization, SonarQube dashboards, and live Grafana/Loki instances require external accounts or service setup. Their manifests and configuration are included, but this report only claims locally verified execution where evidence was captured.", L, y, PAGE_W-L-R); c.showPage()

# 5
y = section(c, "3. Technology Stack", 5)
stack = [["Layer", "Technology", "Purpose"], ["Application", "Node.js 22, Express, TypeScript", "REST API, task workflow and responsive web interface."], ["Persistence", "SQLite (node:sqlite)", "Lightweight per-user task storage for local deployment."], ["Testing", "Jest and Supertest", "Automated API checks including health, metrics and task lifecycle."], ["Containers", "Docker, Docker Compose", "Reproducible local image and service execution."], ["Orchestration", "Kubernetes, Minikube, Helm", "Stable/canary deployment, service discovery, storage and rollout control."], ["Observability", "prom-client, Prometheus config, Grafana dashboard", "Health and metrics output plus dashboard definitions."], ["Automation", "Jenkinsfile, GitHub Actions, Ansible, Terraform, Argo CD", "Defined pipelines, configuration management, infrastructure patterns and GitOps manifests."], ["Security", "npm audit, Trivy policy, Sonar settings, RBAC", "Dependency, image, code-quality and workload hardening controls."]]
add_table(c, stack, L, y, [90, 140, 265]); c.showPage()

# 6
y = section(c, "4. DevSecOps Architecture", 6)
y = para(c, "The delivery path is designed to keep application source, quality controls, deployment definitions, and operational configuration in one versioned project.", L, y, PAGE_W-L-R)
boxes = [("Developer", "Source code and Helm values"), ("Quality Gate", "Lint, type check, tests, audit"), ("Container", "Docker build and image hardening"), ("Kubernetes", "Helm stable/canary release"), ("Operations", "Health, metrics, logs and rollout history")]
x, by = L, y-20
for title, detail in boxes:
    c.setFillColor(PALE); c.roundRect(x, by-48, 94, 48, 6, fill=1, stroke=0)
    c.setFillColor(colors.black); c.setFont("Times-Bold", 9); c.drawCentredString(x+47, by-18, title)
    c.setFont("Times-Roman", 6.8); c.drawCentredString(x+47, by-32, detail[:19]);
    if x < 420: c.setStrokeColor(BLUE); c.line(x+96, by-24, x+108, by-24); c.line(x+105, by-21, x+108, by-24); c.line(x+105, by-27, x+108, by-24)
    x += 101
y = by - 80
y = para(c, "<b>Application flow:</b> a user interacts with the browser UI, which calls protected REST endpoints. The service stores users and tasks in SQLite and exposes /health and /metrics. In the Kubernetes path, a ClusterIP Service routes traffic to stable and canary Pods, while a PVC provides persistent storage for the stable workload.", L, y, PAGE_W-L-R)
y = para(c, "<b>Release control:</b> the Helm chart creates a rolling-update Deployment and a separate optional canary Deployment. Kubernetes readiness/liveness probes prevent traffic from reaching a Pod before it is healthy. Helm revision history provides an auditable release record.", L, y, PAGE_W-L-R); c.showPage()

# 7
y = section(c, "5. Build, Test and Quality Validation", 7)
y = para(c, "The quality gate is based on standard Node.js project commands: linting identifies style and static-analysis issues, the TypeScript compiler checks types, Jest/Supertest exercises the API behavior, and the production build emits JavaScript into the distribution folder.", L, y, PAGE_W-L-R)
y = add_image(c, "tests", y, "Figure 1. Automated API test suite - 4 tests passed.", 235)
y = add_image(c, "build", y, "Figure 2. TypeScript production build completed successfully.", 165)
c.showPage()

# 8
y = section(c, "6. Docker Containerization", 8)
y = para(c, "The project uses a multi-stage Dockerfile. The build stage installs dependencies and compiles TypeScript; the runtime stage copies only production dependencies and compiled output. The runtime executes as UID/GID 10001, which allows Kubernetes to verify that the container is non-root.", L, y, PAGE_W-L-R)
y = para(c, "Docker Compose provides a simple local launch path and mounts a data volume for the SQLite database. The captured output confirms image construction, container recreation, server startup on port 3000, and a successful health request.", L, y, PAGE_W-L-R)
y = add_image(c, "docker", y, "Figure 3. Docker Compose image build and healthy Task Manager container.", 315)
c.showPage()

# 9
y = section(c, "7. Application Health, Metrics and User Interface", 9)
y = para(c, "The health endpoint returns a JSON status response suitable for probes and external health checks. The /metrics endpoint provides Prometheus text exposition with runtime metrics and HTTP request counters. The browser interface supports account creation, login, task addition, task status changes, and deletion.", L, y, PAGE_W-L-R)
y = add_image(c, "health", y, "Figure 4. Health endpoint response confirms the local service is available.", 82)
y = add_image(c, "app", y, "Figure 5. Task Manager UI accessed through the Kubernetes port-forward (personal email redacted).", 158)
y = add_image(c, "metrics", y, "Figure 6. Prometheus-format metrics include Node.js runtime and HTTP request data.", 150)
c.showPage()

# 10
y = section(c, "8. Kubernetes Deployment", 10)
y = para(c, "Minikube was started with the Docker driver. The application image was built directly into Minikube's image store as task-manager:local. Helm then installed/upgraded the task-manager release using imagePullPolicy=Never, which prevents an unnecessary remote image pull during local demonstration.", L, y, PAGE_W-L-R)
y = para(c, "The release runs in the task-manager namespace and declares stable replicas, an optional canary replica, a ClusterIP service, ConfigMap, Secret, service account and persistent volume claim. The successful Helm response confirms the release revision and namespace.", L, y, PAGE_W-L-R)
y = add_image(c, "helm", y, "Figure 6. Helm release task-manager successfully upgraded in the task-manager namespace.", 250)
c.showPage()

# 11
y = section(c, "9. Kubernetes Resources and Persistent Storage", 11)
y = para(c, "The deployed resources show two stable Task Manager Pods and one canary Pod, all in Running state. The Service exposes TCP port 80 inside the cluster and forwards to the application's port 3000. The PersistentVolumeClaim is Bound with 1 GiB ReadWriteOnce storage, demonstrating Kubernetes storage provisioning for the application data.", L, y, PAGE_W-L-R)
y = add_image(c, "resources", y, "Figure 7. Stable and canary Pods running; Service created; 1 GiB PVC bound.", 350)
c.showPage()

# 12
y = section(c, "10. Rolling Update, Rollback and Traceability", 12)
y = para(c, "The stable Deployment uses Kubernetes RollingUpdate strategy with maxUnavailable=0 and maxSurge=1. This supports a controlled replacement of Pods during release changes. Readiness and liveness endpoints are used to validate that a container is able to serve before it is treated as ready.", L, y, PAGE_W-L-R)
y = para(c, "The project contains a rollback script and Helm maintains release history. The captured deployment history shows revision 1 for the Kubernetes Deployment. Future updates create further revisions that can be inspected or rolled back using kubectl rollout undo or Helm rollback after validation.", L, y, PAGE_W-L-R)
y = add_image(c, "history", y, "Figure 8. Deployment rollout history provides a traceable Kubernetes revision record.", 150)
steps = [["Operation", "Command / approach"], ["Validate", "kubectl rollout status deployment/task-manager -n task-manager"], ["Inspect history", "kubectl rollout history deployment/task-manager -n task-manager"], ["Rollback", "kubectl rollout undo deployment/task-manager -n task-manager"], ["Helm rollback", "helm rollback task-manager <revision> -n task-manager"]]
add_table(c, steps, L, y, [150, 345]); c.showPage()

# 13
y = section(c, "11. Infrastructure as Code and Configuration Management", 13)
y = para(c, "The source package includes provider-neutral Terraform module scaffolding with variables and outputs, allowing infrastructure inputs to be managed declaratively once a cloud provider and account are approved. It does not claim an actual cloud resource deployment in this report.", L, y, PAGE_W-L-R)
y = para(c, "Ansible playbooks are included to install and configure prerequisites on supported hosts, including Docker, Kubernetes tools, and Helm-related deployment steps. These are versioned automation assets. They should be applied only to explicitly approved target hosts because configuration management changes remote machines.", L, y, PAGE_W-L-R)
iac = [["Artifact", "Purpose", "Status in this report"], ["Terraform root/module", "Variables, outputs and platform module structure", "Configured; not applied to a cloud account."], ["Ansible playbook", "Host prerequisite and deployment automation", "Provided; not run against a remote host."], ["Helm chart", "Kubernetes release template", "Executed locally on Minikube."], ["Kubernetes manifests", "Namespace, storage, policies and examples", "Included; selected chart resources executed locally."]]
add_table(c, iac, L, y, [105, 205, 185]); c.showPage()

# 14
y = section(c, "12. GitOps and Continuous Delivery", 14)
y = para(c, "The repository includes a Jenkinsfile and GitHub Actions workflows defining checkout, quality checks, dependency/security steps, image construction, optional registry publishing, and deployment handoff. It also includes an Argo CD Application manifest that can synchronize the Helm chart when connected to a Git repository and an Argo CD installation.", L, y, PAGE_W-L-R)
y = para(c, "GitOps separates the desired deployment state from manual cluster changes. A pull request or approved merge can update an image value in version control; Argo CD then compares the desired manifests with cluster state and applies the change according to its synchronization policy.", L, y, PAGE_W-L-R)
gitops = [["Stage", "Defined control"], ["Source", "Versioned TypeScript application, Helm chart, scripts and manifests."], ["CI", "Jenkinsfile and GitHub Actions run quality/security-oriented workflow steps."], ["Image", "Dockerfile builds an immutable container artifact; registry details are environment-specific."], ["Delivery", "Helm applies the chart; update-gitops-image.sh supports desired-state image changes."], ["GitOps", "Argo CD Application manifest references the chart path for connected environments."]]
y = add_table(c, gitops, L, y, [115, 380])
y = para(c, "<b>Evidence boundary:</b> hosted CI, GitHub registry publishing and an Argo CD dashboard were not live-tested in the captured local session. They remain configured project deliverables, not claimed runtime results.", L, y, PAGE_W-L-R); c.showPage()

# 15
y = section(c, "13. Canary Delivery Strategy", 15)
y = para(c, "The Helm chart defines a stable Deployment and a separate canary Deployment, differentiated by a track label. The Service selector matches the application label so both tracks are addressable during a controlled rollout. This creates a lightweight local demonstration of parallel stable/canary workload delivery.", L, y, PAGE_W-L-R)
y = para(c, "At validation time, the cluster showed two stable Pods and one canary Pod in Running state. A production traffic-splitting solution would typically add an ingress controller, service mesh, or progressive delivery controller; the project documents the base workload-level canary configuration and validation commands.", L, y, PAGE_W-L-R)
y = add_image(c, "resources", y, "Figure 9. The running resource list includes the task-manager-canary Pod alongside stable Pods.", 310)
c.showPage()

# 16
y = section(c, "14. Monitoring and Centralized Logging", 16)
y = para(c, "Observability begins with endpoints that are available to the application itself. The /health endpoint is used by Kubernetes probes, while /metrics exposes Prometheus-format metrics. The project includes Prometheus alert definitions and a Grafana dashboard JSON file for a connected monitoring installation.", L, y, PAGE_W-L-R)
y = para(c, "For logs, the code emits structured server logs and the repository includes Fluentd and Loki/Promtail configuration examples. In a connected environment, Fluentd or Promtail can collect Kubernetes/container logs and forward them for search and visualization. A live Grafana or Loki screenshot was not captured in this local validation session.", L, y, PAGE_W-L-R)
y = add_image(c, "metrics", y, "Figure 10. Application metrics endpoint used as the Prometheus scrape target.", 260)
c.showPage()

# 17
y = section(c, "15. Security Controls", 17)
y = para(c, "Security is applied across the lifecycle rather than as a single late-stage activity. The project uses dependency checks, static-analysis configuration, container hardening, Kubernetes security context controls, RBAC, secret separation, and network-policy assets.", L, y, PAGE_W-L-R)
security = [["Control", "Implementation"], ["Dependency hygiene", "npm audit runs in quality workflows; the captured image build reported 0 vulnerabilities after pruning development dependencies."], ["Image hardening", "Multi-stage image; Node Alpine runtime; non-root numeric UID/GID 10001; production dependencies only."], ["Pod controls", "runAsNonRoot, RuntimeDefault seccomp, allowPrivilegeEscalation=false, capability drop ALL, read-only root filesystem."], ["Secret handling", "AUTH_SECRET is supplied via Kubernetes Secret / environment configuration; a secret example is provided instead of committing credentials."], ["Access control", "ServiceAccount and RBAC manifest define scoped workload identity settings."], ["Security tooling", "Trivy policy and SonarQube project settings are included for connected CI environments."]]
y = add_table(c, security, L, y, [125, 370])
y = para(c, "The initial Minikube deployment revealed that Kubernetes could not verify a named non-root image user. The image was updated to numeric UID/GID 10001 and redeployed successfully. This demonstrates why runtime policy checks are useful.", L, y, PAGE_W-L-R); c.showPage()

# 18
y = section(c, "16. Results and Challenges", 18)
y = para(c, "<b>Results achieved:</b> the application passed its captured automated tests, compiled successfully, built into a Docker image, served health and metrics endpoints, and was deployed by Helm to Minikube. The final cluster evidence showed two stable Pods and one canary Pod running, a ClusterIP Service, and a Bound persistent volume claim. The application was accessed through kubectl port-forward at localhost:3000.", L, y, PAGE_W-L-R)
y = para(c, "<b>Challenges and resolution:</b>", L, y, PAGE_W-L-R, subhead)
challenges = [["Challenge", "Resolution"], ["Minikube command was initially unavailable", "Installed Minikube, started a Docker-driver cluster, and confirmed kubectl configuration."], ["Docker BuildKit 404 when targeting Minikube", "Used minikube image build to construct the local image in the cluster image store."], ["Helm YAML parse error", "Corrected the deployment and Service metadata template structure; linted the chart before redeploying."], ["CreateContainerConfigError", "Inspected Pod events, identified a non-numeric image user, rebuilt image with numeric UID/GID 10001, and rolled out successfully."], ["Personal data in UI evidence", "Redacted the email address from the report screenshot while retaining functional evidence."]]
add_table(c, challenges, L, y, [175, 320]); c.showPage()

# 19
y = section(c, "17. Future Scope and Conclusion", 19)
y = para(c, "Future work can connect the repository to a remote GitHub repository, registry, Jenkins server, SonarQube server, Argo CD installation, and Prometheus/Grafana/Loki stack. Other extensions include ingress/TLS, an external managed database, workload autoscaling demonstration, policy-as-code enforcement, and progressive traffic splitting with a service mesh or Argo Rollouts.", L, y, PAGE_W-L-R)
y = para(c, "<b>Conclusion:</b> The DevSecOps Task Manager provides a working local example of application delivery through quality validation, containerization, Kubernetes deployment and operational endpoints. Its evidence demonstrates a successful Helm deployment on Minikube, persistent storage, stable/canary Pods, health/metrics access, and rollout traceability. The source package also provides practical, reproducible configuration for the next stage of connected CI/CD, GitOps, monitoring, logging and cloud validation.", L, y, PAGE_W-L-R)
y = para(c, "<b>Submission summary:</b> application source, Docker/Compose assets, Helm chart, Kubernetes manifests, Jenkinsfile, GitHub Actions, Terraform, Ansible, monitoring/logging configuration, security assets, GitOps manifest, screenshots, and this report are organized as one capstone submission.", L, y, PAGE_W-L-R)
c.setFillColor(BLUE); c.setFont("Times-Italic", 12); c.drawCentredString(PAGE_W/2, 250, "End of Report")
c.showPage()

c.save()
print(OUT)
