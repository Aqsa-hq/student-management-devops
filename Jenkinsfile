pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('GitHub Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Docker Validation') {
            steps {
                sh 'docker compose config -q'
            }
        }

        stage('Build and Deploy') {
            steps {
                sh 'docker compose up -d --build'
            }
        }

        stage('Application Health Check') {
            steps {
                sh '''
                for i in $(seq 1 30); do
                    if curl -fsS http://127.0.0.1:8088/api/health; then
                        echo "Application is healthy"
                        exit 0
                    fi
                    sleep 2
                done

                docker compose ps
                docker compose logs --tail=100
                exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker compose ps || true'
        }

        success {
            echo 'CI/CD PIPELINE SUCCESSFUL'
        }

        failure {
            echo 'CI/CD PIPELINE FAILED'
            sh 'docker compose logs --tail=100 || true'
        }
    }
}
