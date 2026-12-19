pipeline {
    agent { label 'python' }
    options {
        timeout(time: 15, unit: 'MINUTES')
    }
    parameters {
        choice(name: 'ENVIRONMENT', choices: ['stage', 'dev', 'prod'], description: 'Окружение')
        choice(name: 'BROWSER', choices: ['chrome', 'firefox'], description: 'Браузер')
        choice(name: 'RESOLUTION', choices: ['1280x800', '1440x900', '1920x1080'], description: 'Разрешение')
        string(name: 'BASE_URL', defaultValue: 'https://example.org/', description: 'Страница с заголовком h1')
        string(name: 'SELENOID_URL', defaultValue: '', description: 'HTTPS endpoint с /wd/hub')
        string(name: 'BROWSER_VERSION', defaultValue: '', description: 'Версия из Selenoid. Пустое поле оставляет версию по умолчанию')
        booleanParam(name: 'HEADLESS', defaultValue: true, description: 'Запустить браузер в headless')
    }
    stages {
        stage('Install dependencies') {
            steps {
                sh '''
                    set -eu
                    rm -f reports/junit.xml
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }
        stage('Test') {
            steps {
                script {
                    if (!params.SELENOID_URL?.trim()) {
                        error('Укажите SELENOID_URL в Build with Parameters')
                    }
                }
                withCredentials([file(credentialsId: 'qa-guru-selenoid-dotenv', variable: 'SELENOID_ENV_FILE')]) {
                    sh '''
                        set +x
                        .venv/bin/python -m pytest . -s --junitxml=reports/junit.xml \
                            --environment="$ENVIRONMENT" --base-url="$BASE_URL" \
                            --selenoid-url="$SELENOID_URL" --browser="$BROWSER" \
                            --browser-version="$BROWSER_VERSION" --headless="$HEADLESS" \
                            --resolution="$RESOLUTION"
                    '''
                }
            }
        }
    }
    post {
        always {
            junit testResults: 'reports/junit.xml', allowEmptyResults: true
        }
    }
}
