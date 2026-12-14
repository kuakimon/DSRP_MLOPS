pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    environment { IMAGE = 'kuakimon/fraude-api' }

    stages {
        stage('Test') {
            steps { sh 'docker build --target test -t fraude-api:test .' }
        }
        stage('Build') {
            steps { sh 'docker build -t $IMAGE:1.0.0 -t $IMAGE:latest .' }
        }
        stage('Push Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                        usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh '''
                    echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
                    docker push $IMAGE:1.0.0
                    docker push $IMAGE:latest
                    '''
                }
            }
        }
        stage('Deploy Render') {
            steps {
                withCredentials([string(credentialsId: 'render-deploy-hook', variable: 'HOOK')]) {
                    sh 'curl -fsS -X POST "$HOOK"'
                }
            }
        }
    }
}