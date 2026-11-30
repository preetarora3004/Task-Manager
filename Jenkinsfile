pipeline {
  agent any
  environment { IMAGE = "ghcr.io/${env.GITHUB_ORG ?: 'REPLACE_ME'}/task-manager:${env.GIT_COMMIT.take(7)}" }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Install and test') { steps { sh 'npm ci && npm run lint && npm run typecheck && npm test' } }
    stage('Security') { steps { sh 'npm audit --audit-level=high'; sh 'trivy fs --severity HIGH,CRITICAL --exit-code 1 .' } }
    stage('SonarQube') { when { expression { return env.SONARQUBE_URL } } steps { withSonarQubeEnv('SonarQube') { sh 'sonar-scanner' } } }
    stage('Build and scan image') { steps { sh 'docker build -t $IMAGE .'; sh 'trivy image --severity HIGH,CRITICAL --exit-code 1 $IMAGE' } }
    stage('Publish image') { when { branch 'main' } steps { withCredentials([usernamePassword(credentialsId: 'ghcr-credentials', usernameVariable: 'REGISTRY_USER', passwordVariable: 'REGISTRY_TOKEN')]) { sh 'echo "$REGISTRY_TOKEN" | docker login ghcr.io -u "$REGISTRY_USER" --password-stdin && docker push $IMAGE' } } }
    stage('GitOps update') { when { branch 'main' } steps { sh './scripts/update-gitops-image.sh $IMAGE' } }
  }
}
