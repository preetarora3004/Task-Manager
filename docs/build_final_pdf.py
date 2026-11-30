from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
    KeepTogether
)
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "Preet_Arora_DevSecOps_Task_Manager_Capstone_Report.pdf"
TMP = ROOT / "tmp" / "pdfs"
TMP.mkdir(parents=True, exist_ok=True)
OUT.parent.mkdir(parents=True, exist_ok=True)

SCREEN = Path("/var/folders/tf/1f9pqqts5kdbzqyd9x7ml2jc0000gn/T/TemporaryItems")
shots = {
    "build": SCREEN / "NSIRD_screencaptureui_JXFL1R/Screenshot 2026-11-30 at 12.22.03\u202fPM.png",
    "docker": SCREEN / "NSIRD_screencaptureui_2nPeIM/Screenshot 2026-11-30 at 12.22.32\u202fPM.png",
    "health": SCREEN / "NSIRD_screencaptureui_tX4iXU/Screenshot 2026-11-30 at 12.27.44\u202fPM.png",
    "metrics": SCREEN / "NSIRD_screencaptureui_1sIGFE/Screenshot 2026-11-30 at 12.27.57\u202fPM.png",
    "tests": SCREEN / "NSIRD_screencaptureui_82At3P/Screenshot 2026-11-30 at 12.33.15\u202fPM.png",
    "helm": SCREEN / "NSIRD_screencaptureui_67lUOB/Screenshot 2026-11-30 at 12.47.23\u202fPM.png",
    "resources": SCREEN / "NSIRD_screencaptureui_KLEPnU/Screenshot 2026-11-30 at 12.51.32\u202fPM.png",
    "forward": SCREEN / "NSIRD_screencaptureui_ynsFPa/Screenshot 2026-11-30 at 12.52.01\u202fPM.png",
    "app": SCREEN / "NSIRD_screencaptureui_bcegvJ/Screenshot 2026-11-30 at 12.53.08\u202fPM.png",
    "history": SCREEN / "NSIRD_screencaptureui_sulNPs/Screenshot 2026-11-30 at 12.54.10\u202fPM.png",
}

# Preserve the application evidence without publishing the student's email address.
app_redacted = TMP / "task-manager-ui-redacted.png"
source_app = shots["app"]
if source_app.exists():
    app_image = PILImage.open(source_app).convert("RGB")
    draw = ImageDraw.Draw(app_image)
    # These regions contain the signed-in email and the pre-filled registration email.
    draw.rectangle((670, 530, 1370, 600), fill=(255, 255, 255))
    draw.rectangle((685, 775, 1440, 855), fill=(255, 255, 255))
    app_image.save(app_redacted)
    shots["app"] = app_redacted

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=28, leading=34, alignment=TA_CENTER, textColor=colors.HexColor("#0d4f8b"), spaceAfter=18))
styles.add(ParagraphStyle(name="CoverMeta", parent=styles["Normal"], fontSize=14, leading=22, alignment=TA_CENTER, textColor=colors.HexColor("#26364a")))
styles.add(ParagraphStyle(name="H1Blue", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=23, textColor=colors.HexColor("#0d4f8b"), spaceBefore=8, spaceAfter=10))
styles.add(ParagraphStyle(name="H2Blue", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=colors.HexColor("#164f7d"), spaceBefore=7, spaceAfter=6))
styles.add(ParagraphStyle(name="BodyClean", parent=styles["BodyText"], fontSize=10.2, leading=15, spaceAfter=7))
styles.add(ParagraphStyle(name="Caption", parent=styles["BodyText"], fontSize=8.8, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#3b4a5a"), spaceBefore=4, spaceAfter=10))
styles.add(ParagraphStyle(name="University", parent=styles["Title"], fontName="Times-Roman", fontSize=24, leading=30, alignment=TA_CENTER, textColor=colors.black, spaceAfter=12))
styles.add(ParagraphStyle(name="Course", parent=styles["Title"], fontName="Times-Roman", fontSize=18, leading=23, alignment=TA_CENTER, textColor=colors.HexColor("#2f5fa6"), spaceAfter=15))
styles.add(ParagraphStyle(name="CoverLabel", parent=styles["Normal"], fontName="Times-Roman", fontSize=17, leading=23, alignment=TA_CENTER, textColor=colors.black, spaceAfter=5))
styles.add(ParagraphStyle(name="CoverProject", parent=styles["Title"], fontName="Times-Roman", fontSize=22, leading=28, alignment=TA_CENTER, textColor=colors.black, spaceAfter=37))
styles.add(ParagraphStyle(name="CoverName", parent=styles["Normal"], fontName="Times-Roman", fontSize=17, leading=25, alignment=TA_CENTER, textColor=colors.black, spaceAfter=30))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#d7e1eb"))
    canvas.line(42, 35, A4[0] - 42, 35)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#53677b"))
    canvas.drawString(42, 22, "DevSecOps Task Manager Capstone - Preet Arora (2301010118)")
    canvas.drawRightString(A4[0] - 42, 22, f"Page {doc.page}")
    canvas.restoreState()

def add_image(story, key, caption, max_h=4.45):
    path = shots[key]
    if not path.exists():
        story.append(Paragraph(f"Evidence unavailable: {caption}", styles["BodyClean"]))
        return
    img = ImageReader(str(path))
    w, h = img.getSize()
    max_w = 6.85 * inch
    scale = min(max_w / w, (max_h * inch) / h)
    flow = Image(str(path), width=w * scale, height=h * scale)
    flow.hAlign = "CENTER"
    story.append(KeepTogether([flow, Paragraph(caption, styles["Caption"])]))

story = []
logo = TMP / "kmu-logo.png"
story += [Spacer(1, .62 * inch), Paragraph("KR MANGALAM UNIVERSITY", styles["University"]), Spacer(1, .62 * inch)]
if logo.exists():
    mark = Image(str(logo), width=1.20 * inch, height=1.20 * inch)
    mark.hAlign = "CENTER"
    story += [mark]
story += [Spacer(1, .50 * inch), Paragraph("DevOps and Automation Lab", styles["Course"]), Paragraph("ENSP461", styles["CoverLabel"]), Spacer(1, .15 * inch), Paragraph("Project", styles["CoverLabel"]), Paragraph("DevSecOps Task Manager", styles["CoverProject"]), Paragraph("Submitted to", styles["CoverLabel"]), Paragraph("Abhishek Kumar Tiwari", styles["CoverName"]), Paragraph("Submitted by", styles["CoverLabel"]), Paragraph("Preet Arora  |  2301010118", styles["CoverName"]), Spacer(1, .60 * inch), Paragraph("B.Tech CSE AI/ML - (A)", styles["CoverLabel"]), PageBreak()]

story += [Paragraph("1. Problem Statement and Objectives", styles["H1Blue"]), Paragraph("The project implements a Task Manager web application and demonstrates how its delivery can be made reproducible, observable, and safer through DevSecOps practices.", styles["BodyClean"]), Paragraph("Objectives", styles["H2Blue"])]
objectives = [
    ["Application", "Responsive web UI, registration/login, task creation, task status updates, deletion, REST API, SQLite persistence, and error handling."],
    ["Quality", "TypeScript build, linting, automated API tests, dependency audit, and container packaging."],
    ["Delivery", "Docker Compose for local execution; Helm chart for Kubernetes stable/canary deployment; Minikube validation."],
    ["Operations", "Health endpoint, Prometheus metrics endpoint, Kubernetes probes, persistent volume, ConfigMap, Secret, service account, RBAC, and rollout history."],
]
t = Table(objectives, colWidths=[1.15 * inch, 5.65 * inch], repeatRows=0)
t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#edf4fa")), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 9.5), ("LEADING", (0, 0), (-1, -1), 13), ("GRID", (0, 0), (-1, -1), .3, colors.HexColor("#c6d4e1")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
story += [t, Spacer(1, 12), Paragraph("2. Architecture", styles["H1Blue"]), Paragraph("Developer -> source control and CI configuration -> lint, type-check, tests and security checks -> Docker image -> Helm release on Kubernetes -> health and metrics -> monitoring/logging configuration -> end user.", styles["BodyClean"]), Paragraph("The implementation uses Node.js/Express/TypeScript, SQLite, Docker, Docker Compose, Kubernetes/Minikube, Helm, Prometheus-compatible metrics, and supporting Terraform, Ansible, Jenkins, GitOps, logging, and security configuration files.", styles["BodyClean"]), PageBreak()]

story += [Paragraph("3. Application and Quality Validation", styles["H1Blue"]), Paragraph("The application exposes a browser interface and REST endpoints. Automated tests validate health and metrics responses, user registration/login behavior, protected task operations, task lifecycle persistence, and invalid input handling.", styles["BodyClean"])]
add_image(story, "tests", "Figure 1. Automated test suite: 4 tests passed.", 4.1)
add_image(story, "build", "Figure 2. TypeScript production build completed successfully.", 3.2)
story.append(PageBreak())

story += [Paragraph("4. Containerized Application and Observability", styles["H1Blue"]), Paragraph("The multi-stage Docker image builds the TypeScript application, installs production dependencies, runs as a non-root numeric user, and exposes the service on port 3000. Docker Compose was used to build and start the application locally.", styles["BodyClean"])]
add_image(story, "docker", "Figure 3. Docker Compose image build and healthy application container.", 4.0)
add_image(story, "health", "Figure 4. Health endpoint response: status ok, version local-compose.", 2.8)
story.append(PageBreak())

story += [Paragraph("5. Metrics Evidence", styles["H1Blue"]), Paragraph("The /metrics endpoint exports Prometheus-format runtime and application metrics. The captured metric output includes HTTP request totals with method, route, and HTTP status labels.", styles["BodyClean"])]
add_image(story, "metrics", "Figure 5. Prometheus-format Node.js and HTTP request metrics are exposed by the application.", 5.35)
story.append(PageBreak())

story += [Paragraph("6. Kubernetes Deployment with Helm", styles["H1Blue"]), Paragraph("A local image was built for Minikube and deployed through the Helm chart. The release completed successfully in the task-manager namespace. The chart includes stable replicas plus a canary deployment, service, configuration objects, persistent storage, health probes, resource constraints, and hardened runtime settings.", styles["BodyClean"])]
add_image(story, "helm", "Figure 6. Helm release upgrade completed successfully in the task-manager namespace.", 4.0)
add_image(story, "resources", "Figure 7. Stable and canary pods running; ClusterIP service available; 1 GiB persistent volume claim bound.", 4.55)
story.append(PageBreak())

story += [Paragraph("7. Kubernetes Access and Application Demonstration", styles["H1Blue"]), Paragraph("The Kubernetes Service was exposed locally using kubectl port-forward. Browser traffic to localhost:3000 was forwarded to the in-cluster Task Manager service. The application screenshot demonstrates an authenticated user, a persisted task, and task status controls.", styles["BodyClean"])]
add_image(story, "forward", "Figure 8. kubectl port-forward maps localhost:3000 to the Kubernetes service.", 3.0)
add_image(story, "app", "Figure 9. Task Manager accessed through the forwarded Kubernetes service.", 4.55)
story.append(PageBreak())

story += [Paragraph("8. Rollout Traceability and Security", styles["H1Blue"]), Paragraph("Deployment history is available through Kubernetes rollout commands. The delivery configuration also provides readiness/liveness probes, rolling-update strategy, a non-root runtime, dropped Linux capabilities, RuntimeDefault seccomp, ConfigMap/Secret separation, a persistent volume claim, and RBAC configuration. Jenkins, GitHub Actions, SonarQube settings, Trivy policy, Argo CD configuration, Fluentd, Prometheus alerts, and Grafana dashboard definitions are included in the source package for subsequent connected-environment validation.", styles["BodyClean"])]
add_image(story, "history", "Figure 10. Kubernetes deployment revision history for task-manager.", 2.2)
story += [Paragraph("9. Results and Conclusion", styles["H1Blue"]), Paragraph("The task manager was successfully built, tested, containerized, exposed through health and metrics endpoints, deployed by Helm to a Minikube Kubernetes cluster, and accessed through a Kubernetes service port-forward. At the time of evidence collection, two stable pods and one canary pod were running, and the application persistent volume claim was bound. This provides end-to-end local deployment evidence for the core DevSecOps workflow.", styles["BodyClean"]), Paragraph("Future Scope", styles["H2Blue"]), Paragraph("A remote GitHub repository and credentials are needed to demonstrate hosted CI/CD, GHCR publishing, Argo CD synchronization, SonarQube analysis, and a live Prometheus/Grafana/Loki stack. These integration configurations are supplied in the project but should only be claimed as executed after corresponding external service evidence is captured.", styles["BodyClean"])]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=42, leftMargin=42, topMargin=45, bottomMargin=48, title="DevSecOps Task Manager Capstone Report", author="Preet Arora")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
