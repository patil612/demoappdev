# Self-Healing DevOps Pipeline — Demo App

![Pipeline](https://img.shields.io/badge/Pipeline-Jenkins-blue)
![Flask](https://img.shields.io/badge/App-Flask%203.0-green)
![Docker](https://img.shields.io/badge/Container-Docker-blue)
![Status](https://img.shields.io/badge/Status-Healthy-brightgreen)

A small Flask web application built to work **out-of-the-box** with the [Self-Healing DevOps Pipeline](https://github.com/patil612/self-healing-devops-pipeline) project.

## 📁 Repository Structure

```
demoappdev/
├── Jenkinsfile              ← Pipeline definition (identical to main project)
├── app/
│   ├── app.py               ← Flask web application with health endpoint
│   ├── requirements.txt     ← Python dependencies (Flask + Gunicorn)
│   └── Dockerfile           ← Container build instructions
└── scripts/
    ├── notifier.py          ← Slack/webhook notification script
    └── anomaly_detector.py  ← Log anomaly detection script
```

## 🚀 How to Use with the Self-Healing Pipeline

1. Start your self-healing project:
   ```powershell
   .\START_EVERYTHING.ps1
   ```

2. Open the Dashboard at **http://localhost:3000**

3. In the **Repository Settings** panel, paste:
   ```
   https://github.com/patil612/demoappdev.git
   ```
   and click **Update Repository**

4. Go to **Jenkins** at http://localhost:8080 → Click **Build Now**

5. Watch the pipeline execute through all stages on the dashboard! 🎉

## 🌐 App Endpoints

| Route | Description |
|---|---|
| `GET /` | Main page + health check (HTTP 200) |
| `GET /health` | JSON health status |
| `GET /info` | App metadata |
| `GET /simulate/crash` | Triggers self-healing by crashing the app |
| `GET /simulate/latency` | Simulates 10s response delay |
| `GET /simulate/missing_dep` | Simulates missing Python module error |

## 🔧 Pipeline Stages

1. **Setup** — Kubeconfig translation
2. **Notify Start** — Optional Slack notification  
3. **DevSecOps Scan** — Bandit SAST + Safety dependency check
4. **Build** — Docker image build (`flask-app-healing:latest`)
5. **Deploy** — Docker run (falls back from Kubernetes gracefully)
6. **Test & Health Check** — 5 retry attempts on port 5000
7. **Post** — Success tag or self-healing rollback
