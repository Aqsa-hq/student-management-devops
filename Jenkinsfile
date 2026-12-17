pipeline {
    agent any

    triggers {
        pollSCM('H/5 * * * *')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout from GitHub') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Validate Docker Compose') {
            steps {
                sh 'docker compose --profile testing config -q'
            }
        }

        stage('Build and Deploy 3-Tier Application') {
            steps {
                sh 'docker compose --profile testing up -d --build'
            }
        }

        stage('Application Health Check') {
            steps {
                sh '''
                    for attempt in $(seq 1 30); do
                        if curl --fail --silent http://127.0.0.1:8088/api/health; then
                            echo "Application and database are healthy"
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

        stage('Selenium Browser Test') {
            steps {
                sh '''
                    for attempt in $(seq 1 30); do
                        if curl --fail --silent http://127.0.0.1:4444/status | grep -q '"ready": true'; then
                            break
                        fi
                        sleep 2
                    done

                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install selenium==4.27.1

                    APP_URL=http://host.docker.internal:8088 \\
                    SELENIUM_REMOTE_URL=http://127.0.0.1:4444/wd/hub \\
                    .venv/bin/python tests/test_selenium.py
                '''
            }
        }
    }

    post {
        always {
            sh 'docker compose ps || true'
        }
        success {
            echo 'SUCCESS: GitHub checkout, Docker deployment and Selenium test completed.'
        }
        failure {
            echo 'FAILED: Review the Console Output and Docker logs.'
            sh 'docker compose logs --no-color --tail=100 || true'
        }
    }
}
