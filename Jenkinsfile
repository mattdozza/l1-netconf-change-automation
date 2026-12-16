// CI/CD pipeline for the L1 NETCONF change automation tool.
//
// Jenkins credentials to create (Manage Jenkins > Credentials):
//   iosxe-sandbox    Username with password  (NETCONF login for the switch)
//   webex-bot-token  Secret text             (Webex bot access token)
//   webex-room-id    Secret text             (L1 + L2 support space id)

pipeline {
    agent any

    parameters {
        booleanParam(name: 'LIVE_CHANGE', defaultValue: false,
                     description: 'Apply changes/l1_request.yaml to the real switch (main branch only)')
    }

    triggers {
        githubPush()
        pollSCM('H/5 * * * *')
    }

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        DEVICE_HOST = '10.10.20.181'   // DevNet Catalyst 9300 sandbox, reached over the sandbox VPN
        DEVICE_PORT = '830'
    }

    stages {
        stage('Install dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. .venv/bin/activate && flake8 l1change tests'
            }
        }

        stage('Unit tests') {
            steps {
                sh '. .venv/bin/activate && python -m pytest --junitxml=reports/junit.xml'
            }
            post {
                always {
                    junit 'reports/junit.xml'
                }
            }
        }

        stage('Change workflow (mock device)') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python -m l1change --mock samples/running_config.xml --no-alert
                '''
            }
        }

        stage('Live change') {
            when {
                allOf {
                    branch 'main'
                    expression { params.LIVE_CHANGE }
                }
            }
            steps {
                withCredentials([
                    usernamePassword(credentialsId: 'iosxe-sandbox',
                                     usernameVariable: 'DEVICE_USERNAME',
                                     passwordVariable: 'DEVICE_PASSWORD'),
                    string(credentialsId: 'webex-bot-token', variable: 'WEBEX_BOT_TOKEN'),
                    string(credentialsId: 'webex-room-id', variable: 'WEBEX_ROOM_ID'),
                ]) {
                    sh '. .venv/bin/activate && python -m l1change'
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'output/**', allowEmptyArchive: true
        }
    }
}
