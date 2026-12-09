// CI/CD pipeline for the Employee Management System
// Checkout -> Build -> Test -> Deploy (over SSH to the App EC2) -> Verify
// Secrets: the SSH key lives in Jenkins Credentials (id: app-server-ssh).
//          DB password etc. live only on the App server in /home/ubuntu/ems.env.

pipeline {
    agent any

    environment {
        APP_HOST = '10.0.2.192'          // App EC2 PRIVATE IP (does not change on stop/start)
        IMAGE    = 'ems-app'
        TAG      = "${env.BUILD_NUMBER}" // every build gets its own image tag
    }

    // Jenkins checks GitHub every 2 minutes and builds when main has a new commit.
    // (No inbound firewall rule for GitHub is needed.)
    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty="Commit %h by %an: %s"'
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t $IMAGE:$TAG .'
            }
        }

        stage('Test') {
            steps {
                // Tests use a fake database, so no MySQL is needed here
                sh 'docker run --rm $IMAGE:$TAG python -m pytest -q -p no:cacheprovider'
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([sshUserPrivateKey(credentialsId: 'app-server-ssh',
                                                   keyFileVariable: 'SSH_KEY',
                                                   usernameVariable: 'SSH_USER')]) {
                    sh '''
                        SSH="ssh -i $SSH_KEY -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 $SSH_USER@$APP_HOST"

                        echo "Copying image $IMAGE:$TAG to the App server..."
                        docker save $IMAGE:$TAG | gzip | $SSH "gunzip | docker load"

                        echo "Replacing the running container..."
                        $SSH "docker rm -f ems-app 2>/dev/null || true"
                        $SSH "docker run -d --name ems-app --restart unless-stopped -p 80:5000 --env-file /home/ubuntu/ems.env $IMAGE:$TAG"

                        echo "Removing old images on the App server..."
                        $SSH "docker image prune -af --filter until=48h || true"
                    '''
                }
            }
        }

        stage('Verify') {
            steps {
                sh '''
                    for i in $(seq 1 12); do
                        if curl -fsS http://$APP_HOST/health; then
                            echo ""
                            echo "Application is healthy."
                            exit 0
                        fi
                        echo "Not ready yet, retry $i/12..."
                        sleep 5
                    done
                    echo "Health check FAILED"
                    exit 1
                '''
            }
        }
    }

    post {
        success { echo "Deployed build ${env.BUILD_NUMBER} successfully." }
        failure { echo "Build ${env.BUILD_NUMBER} failed. Open 'Console Output' to see which stage broke." }
        always  { sh 'docker image prune -f || true' }
    }
}
