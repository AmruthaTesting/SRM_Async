// ─────────────────────────────────────────────────────────────────────────────
// Jenkinsfile — SRM Automation Framework (Async Playwright)
//
// Stages:
//   1. Checkout         — pull code from Bitbucket
//   2. Setup Python     — install pip + dependencies (including pytest-asyncio)
//   3. Install Playwright — download browser binaries
//   4. Run Async Tests  — pytest with asyncio_mode=auto (from pytest.ini)
//   5. Generate Report  — build static Allure HTML
//   6. Publish Report   — display in Jenkins UI via Allure Plugin
//   7. Archive          — store screenshots + results as artifacts
//
// Parameters:
//   BROWSER     : chromium | chrome | firefox | webkit  (default: chromium)
//   ENV         : qa | dev | prod                       (default: qa)
//   TEST_MARKER : smoke | regression | file_runs | account | ocr
//   APP_URL     : override URL (blank = use config yml)
//   PARALLEL    : xdist worker count (0 = sequential)
//
// Credentials (Jenkins Credentials Manager):
//   srm-user     : SRM login email     (Secret Text)
//   srm-password : SRM login password  (Secret Text)
// ─────────────────────────────────────────────────────────────────────────────

pipeline {

    agent any

    parameters {
        choice(
            name: 'BROWSER',
            choices: ['chromium', 'chrome', 'firefox', 'webkit'],
            description: 'Browser engine for test execution'
        )
        choice(
            name: 'ENV',
            choices: ['qa', 'dev', 'prod'],
            description: 'Target application environment'
        )
        choice(
            name: 'TEST_MARKER',
            choices: ['regression', 'smoke', 'file_runs', 'account', 'ocr'],
            description: 'Pytest marker — which test subset to run'
        )
        string(
            name: 'APP_URL',
            defaultValue: '',
            description: 'Override application URL (blank = use config yml)'
        )
        string(
            name: 'PARALLEL',
            defaultValue: '0',
            description: 'Parallel workers via pytest-xdist (0 = sequential)'
        )
    }

    environment {
        SRM_USER         = credentials('srm-user')
        SRM_PASSWORD     = credentials('srm-password')
        PYTHONPATH       = "${WORKSPACE}"
        PYTHONUNBUFFERED = '1'
        ENV              = "${params.ENV}"
        GENERATE_REPORT  = 'true'
        PIP_NO_CACHE_DIR = 'off'
    }

    options {
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
        disableConcurrentBuilds()
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                git(
                    branch: 'QA',
                    credentialsId: 'bitbucket-creds',
                    url: 'https://bitbucket.org/perrknight/statreporterautomation.git'
                )
                echo "✅ Branch: ${env.GIT_BRANCH} | Commit: ${env.GIT_COMMIT?.take(8)}"
            }
        }

        stage('Setup Python') {
            steps {
                sh '''
                    echo "── Python version ──────────────────────────"
                    python3 --version

                    echo "── Install Pipenv ──────────────────────────"
                    pip install pipenv --quiet --upgrade

                    echo "── Install project dependencies ────────────"
                    echo "   Includes: pytest-asyncio (REQUIRED for async Playwright)"
                    pipenv install --ignore-pipfile --deploy

                    echo "── Verify pytest-asyncio installed ─────────"
                    pipenv run python -c "import pytest_asyncio; print('pytest-asyncio OK:', pytest_asyncio.__version__)"
                '''
            }
        }

        stage('Install Playwright') {
            steps {
                sh '''
                    echo "── Install browser: ${BROWSER} ─────────────"
                    pipenv run playwright install --with-deps ${BROWSER}
                    pipenv run playwright --version
                '''
            }
        }

        stage('Verify Async Config') {
            // Validate asyncio_mode=auto is present before running tests
            steps {
                sh '''
                    echo "── Checking asyncio_mode in pytest.ini ─────"
                    grep "asyncio_mode" pytest.ini || \
                      { echo "❌ CRITICAL: asyncio_mode = auto missing from pytest.ini!"; exit 1; }
                    echo "✅ asyncio_mode configured correctly"
                '''
            }
        }

        stage('Run Async Tests') {
            steps {
                script {
                    def urlFlag      = params.APP_URL?.trim() ? "--url ${params.APP_URL}" : ""
                    def parallelFlag = params.PARALLEL?.trim() != '0' ? "-n ${params.PARALLEL}" : ""

                    sh """
                        echo "── Test config ─────────────────────────────"
                        echo "  Browser  : ${params.BROWSER}"
                        echo "  Env      : ${params.ENV}"
                        echo "  Marker   : ${params.TEST_MARKER}"
                        echo "  Parallel : ${params.PARALLEL} workers"
                        echo "  Async    : asyncio_mode=auto (pytest.ini)"
                        echo "────────────────────────────────────────────"

                        pipenv run pytest tests/ \\
                            -m ${params.TEST_MARKER} \\
                            --brows ${params.BROWSER} \\
                            --headless \\
                            ${urlFlag} \\
                            ${parallelFlag} \\
                            --alluredir=reports/allure-results \\
                            --reruns 1 \\
                            --reruns-delay 2 \\
                            -v -s \\
                            --tb=short
                    """
                }
            }
            post {
                always {
                    echo "── Async test execution complete ─────────────"
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    pipenv run allure generate -c reports/allure-results \
                        -o reports/allure-report || true
                    echo "── Allure report generated ──────────────────"
                '''
            }
        }

        stage('Publish Report') {
            steps {
                allure([
                    includeProperties: false,
                    jdk              : '',
                    reportBuildPolicy: 'ALWAYS',
                    results          : [[path: 'reports/allure-results']]
                ])
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts(
                    artifacts         : 'reports/**',
                    allowEmptyArchive : true,
                    fingerprint       : true
                )
                echo "── Artifacts archived ───────────────────────"
            }
        }
    }

    post {
        success {
            echo "✅ All async tests PASSED — Build #${env.BUILD_NUMBER}"
        }
        failure {
            echo "❌ Async tests FAILED — Build #${env.BUILD_NUMBER}"
            echo "Check Allure report: ${env.BUILD_URL}allure/"
        }
        unstable {
            echo "⚠️  Some async tests were FLAKY (retried) — Build #${env.BUILD_NUMBER}"
        }
        always {
            cleanWs(
                cleanWhenNotBuilt: false,
                deleteDirs       : true,
                disableDeferredWipeout: true,
                notFailBuild     : true,
                patterns         : [
                    [pattern: 'reports/allure-results/**', type: 'EXCLUDE'],
                    [pattern: 'reports/allure-report/**',  type: 'EXCLUDE'],
                    [pattern: 'reports/screenshots/**',    type: 'EXCLUDE'],
                    [pattern: '.venv/**',                  type: 'INCLUDE'],
                ]
            )
        }
    }
}
