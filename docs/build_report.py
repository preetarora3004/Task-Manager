from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT = Path(__file__).parent / 'DevSecOps_Capstone_Report.docx'
doc = Document()
sec = doc.sections[0]; sec.top_margin = Inches(.75); sec.bottom_margin = Inches(.75); sec.left_margin = Inches(.8); sec.right_margin = Inches(.8)
styles = doc.styles
styles['Normal'].font.name = 'Aptos'; styles['Normal'].font.size = Pt(10.5)
for name, size in [('Title', 24), ('Heading 1', 16), ('Heading 2', 12)]:
    s=styles[name]; s.font.name='Aptos'; s.font.size=Pt(size); s.font.color.rgb=RGBColor(0,0,0)
# LibreOffice inherits a bottom rule from the built-in Title style unless it is removed at style level.
title_pr = styles['Title']._element.get_or_add_pPr(); title_bdr = title_pr.find(qn('w:pBdr'))
if title_bdr is not None: title_pr.remove(title_bdr)

def shade(cell, color='1F4E78'):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement('w:shd'); shd.set(qn('w:fill'), color); tcPr.append(shd)
def table(headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h; shade(c)
        for r in c.paragraphs[0].runs: r.font.color.rgb=RGBColor(255,255,255); r.bold=True
    for ridx,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text=val
            if ridx%2==1: shade(cells[i], 'EAF2F8')
    doc.add_paragraph()
    return t
def bullet(text): doc.add_paragraph(text, style='List Bullet')

p=doc.add_paragraph(style='Title'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('DevSecOps Task Manager Capstone Report')
# Word's built-in Title style may include a colored bottom border; remove it for a plain report title.
pPr = p._p.get_or_add_pPr(); pBdr = pPr.find(qn('w:pBdr'))
if pBdr is not None: pPr.remove(pBdr)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Node.js Express TypeScript delivery platform').italic=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Prepared for faculty evaluation | 30 November 2026')
doc.add_paragraph('This report documents a complete, local-first DevSecOps platform for a Task Manager REST API. It provides code and automation from commit through security gates, container delivery, Kubernetes deployment, observability, canary validation, and rollback. The local application checks passed; infrastructure outcomes not run here are explicitly identified so the evidence remains accurate.')

doc.add_heading('Problem and objective', 1)
doc.add_paragraph('Modern software delivery needs repeatable controls, not individual tools used in isolation. This project implements an integrated lifecycle for a TypeScript/JavaScript application: versioned source, automated verification, vulnerability checks, container packaging, Kubernetes orchestration, infrastructure/configuration automation, observability, and controlled recovery.')
table(['Layer', 'Implementation', 'Purpose'], [
('Application', 'Node.js, Express, TypeScript, SQLite', 'Responsive UI, login, REST API, persistent tasks'),
('CI/CD', 'Jenkins, GitHub Actions, GHCR', 'Automated verification and immutable image publishing'),
('Runtime', 'Docker, Kubernetes, Helm, Minikube', 'Portable local deployment and canary delivery'),
('Automation', 'Terraform, Ansible', 'Reproducible IaC baseline and tool checks'),
('Observability', 'Prometheus, Grafana, Fluentd, Loki', 'Metrics, dashboards, central logs'),
('Security', 'SonarQube, npm audit, Trivy, RBAC', 'Code/image scanning and hardened runtime')])

doc.add_heading('Architecture and delivery flow', 1)
doc.add_paragraph('Developer -> GitHub -> Jenkins -> Docker -> Kubernetes -> Prometheus/Grafana -> Fluentd logging -> End User. Jenkins runs lint, type checks, tests, npm audit, Trivy, optional SonarQube, image publishing, and GitOps handoff to Argo CD.')
doc.add_paragraph('The API is stateless. The chart creates stable and canary Deployments selected by a single Service. The platform applies readiness/liveness probes, resource constraints, a PodDisruptionBudget, HPA, non-root context, dropped Linux capabilities, RuntimeDefault seccomp, and a default-deny NetworkPolicy baseline. Prometheus scrapes /metrics; JSON logs are suited to Promtail/Loki.')

doc.add_heading('Implementation evidence', 1)
table(['Area', 'Evidence in repository'], [
('Application', 'src/ API, taskStore, strict TypeScript, Jest/Supertest tests'),
('Container', 'multi-stage Dockerfile, non-root user, health check, Compose hardening'),
('Pipeline', '.github/workflows/ci.yml and cd.yml'),
('Kubernetes', 'Helm stable/canary templates, namespace, HPA/PDB, NetworkPolicy'),
('Observability', 'Prometheus scrape/alert rules, Grafana datasource, Loki/Promtail config'),
('Automation', 'provider-neutral Terraform and non-destructive Ansible playbook'),
('Recovery', 'deploy.sh health gate, explicit promotion, rollback.sh Helm restore'),
('Sample evidence', 'sample-data/demo.log structured log examples')])

doc.add_heading('Testing evidence and results', 1)
doc.add_paragraph('Executed locally on 29 November 2026:')
table(['Check', 'Result', 'Details'], [
('npm run lint', 'Passed', 'ESLint completed without errors'),
('npm run typecheck', 'Passed', 'Strict TypeScript compilation completed'),
('npm test', 'Passed', '4 of 4 Supertest integration tests passed'),
('npm run build', 'Passed', 'Production JavaScript generated in dist/'),
('Docker build', 'Not run', 'Docker daemon socket unavailable on this workstation'),
('Minikube/Helm/Terraform/Ansible', 'Not run', 'Configurations supplied; tools/cluster not available for evidence'),
('GitHub Actions/GHCR', 'Not run', 'Requires a repository and credentials'),
('Prometheus/Grafana/Loki', 'Not run', 'Requires running observability stack')])
doc.add_paragraph('The tests cover health, task creation/list/update/delete, validation and not-found responses, and the Prometheus metrics endpoint. No cloud or cluster outcome is claimed without an execution record.')

doc.add_heading('Setup and demonstration instructions', 1)
for x in ['Install Node.js 22+, Docker, Minikube, kubectl, Helm, Terraform, and Ansible.', 'Run npm ci && npm run lint && npm run typecheck && npm test.', 'Run docker compose up --build and request http://localhost:3000/health.', 'Run chmod +x scripts/*.sh then ./scripts/demo.sh to build into Minikube, deploy through Helm, and port-forward.', 'For a registry image, run ./scripts/deploy.sh ghcr.io/OWNER/task-manager:TAG. It deploys and checks a canary; use the printed Helm command to promote.', 'Run ./scripts/rollback.sh to restore the prior Helm release.']: bullet(x)

doc.add_heading('Security and recoverability', 1)
doc.add_paragraph('The CI workflow blocks high/critical fixable findings from npm audit and Trivy filesystem/image scans. Secrets are excluded from version control and must be supplied through GitHub and Kubernetes secret stores. The image runs as a non-root user, has a read-only root filesystem, and includes a health check. Immutable commit-SHA tags, Kubernetes probes, Helm history, canary health validation, and the rollback script provide traceability and recovery.')

doc.add_heading('Conclusion and future scope', 1)
doc.add_paragraph('The delivered artifact is an end-to-end, reproducible DevSecOps capstone. It now includes user login, SQLite persistence, a responsive UI, Jenkins, Argo CD GitOps, ConfigMap/Secret/PVC/RBAC, Fluentd, Grafana dashboard, and SonarQube configuration. Before final upload, capture real screenshots of Jenkins, Docker, Kubernetes pods, Grafana, Fluentd logs, Argo CD sync, and a canary rollback; publish the repository and record the optional demonstration video.')

for section in doc.sections:
    footer=section.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER; footer.add_run('DevSecOps Task Manager Capstone | Faculty submission report')
doc.core_properties.title='DevSecOps Task Manager Capstone Report'; doc.core_properties.author='Capstone Project'
doc.save(OUT)
print(OUT)
