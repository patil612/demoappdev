from flask import Flask, jsonify, render_template_string
import sys
import time
import os

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DevOps Demo App | Self-Healing Pipeline</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #0b0f19;
            --card: rgba(17,24,39,0.8);
            --primary: #6366f1;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --text: #f3f4f6;
            --muted: #9ca3af;
            --border: rgba(255,255,255,0.08);
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Outfit', sans-serif;
            background: var(--bg);
            background-image:
                radial-gradient(at 15% 25%, rgba(99,102,241,0.18) 0, transparent 50%),
                radial-gradient(at 85% 75%, rgba(16,185,129,0.12) 0, transparent 50%);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-start;
            padding: 0 1rem 4rem;
        }

        /* ── HEADER ── */
        header {
            width: 100%;
            max-width: 1100px;
            padding: 2rem 0 1.5rem;
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .logo {
            width: 52px; height: 52px;
            border-radius: 14px;
            background: linear-gradient(135deg, var(--primary), #8b5cf6);
            display: flex; align-items: center; justify-content: center;
            font-weight: 800; font-size: 1.5rem;
            box-shadow: 0 0 24px rgba(99,102,241,0.4);
            animation: pulse-logo 2.5s ease-in-out infinite;
        }
        @keyframes pulse-logo {
            0%,100% { box-shadow: 0 0 20px rgba(99,102,241,0.4); }
            50%      { box-shadow: 0 0 40px rgba(99,102,241,0.7); }
        }
        .header-text h1 {
            font-size: 1.6rem; font-weight: 800;
            background: linear-gradient(to right, #fff, #c7d2fe);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .header-text p { font-size: 0.85rem; color: var(--muted); margin-top: 2px; }

        /* ── STATUS BADGE ── */
        .status-pill {
            margin-left: auto;
            display: flex; align-items: center; gap: 8px;
            background: rgba(16,185,129,0.12);
            border: 1px solid rgba(16,185,129,0.3);
            border-radius: 30px;
            padding: 6px 16px;
            font-size: 0.85rem; font-weight: 600; color: var(--success);
        }
        .dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: var(--success);
            animation: blink-dot 1.5s infinite;
        }
        @keyframes blink-dot { 0%,100%{opacity:1} 50%{opacity:0.3} }

        /* ── HERO ── */
        .hero {
            width: 100%; max-width: 1100px;
            text-align: center;
            padding: 3rem 1rem 2rem;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(99,102,241,0.15);
            border: 1px solid rgba(99,102,241,0.3);
            color: #a5b4fc; border-radius: 20px;
            padding: 5px 18px; font-size: 0.8rem; font-weight: 600;
            letter-spacing: 1px; text-transform: uppercase;
            margin-bottom: 1.5rem;
        }
        .hero h2 {
            font-size: clamp(2rem, 5vw, 3.5rem);
            font-weight: 800; line-height: 1.15;
            margin-bottom: 1rem;
            background: linear-gradient(135deg, #fff 30%, #818cf8);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .hero p {
            font-size: 1.05rem; color: var(--muted);
            max-width: 600px; margin: 0 auto 2rem; line-height: 1.7;
        }

        /* ── CARDS ── */
        .cards {
            width: 100%; max-width: 1100px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }
        .card {
            background: var(--card);
            backdrop-filter: blur(16px);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 1.8rem;
            transition: all 0.3s ease;
        }
        .card:hover {
            border-color: rgba(255,255,255,0.15);
            transform: translateY(-4px);
            box-shadow: 0 16px 40px rgba(0,0,0,0.4);
        }
        .card-icon {
            width: 48px; height: 48px;
            border-radius: 12px;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.5rem; margin-bottom: 1rem;
        }
        .icon-blue  { background: rgba(99,102,241,0.2); }
        .icon-green { background: rgba(16,185,129,0.2); }
        .icon-amber { background: rgba(245,158,11,0.2); }
        .icon-red   { background: rgba(239,68,68,0.2); }
        .card h3 { font-size: 1.05rem; font-weight: 700; margin-bottom: 0.5rem; }
        .card p  { font-size: 0.85rem; color: var(--muted); line-height: 1.6; }

        /* ── PIPELINE STAGES ── */
        .pipeline-section {
            width: 100%; max-width: 1100px;
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 2rem;
            margin-bottom: 2rem;
        }
        .section-title {
            font-size: 0.8rem; font-weight: 700; letter-spacing: 1.5px;
            text-transform: uppercase; color: var(--muted); margin-bottom: 1.5rem;
        }
        .stages {
            display: flex;
            align-items: center;
            gap: 0;
            flex-wrap: wrap;
            justify-content: center;
        }
        .stage {
            display: flex; flex-direction: column; align-items: center; gap: 8px;
            min-width: 100px;
        }
        .stage-dot {
            width: 50px; height: 50px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-size: 1.2rem;
            border: 2px solid;
            transition: all 0.4s ease;
        }
        .stage-dot.done  { background: var(--success); border-color: var(--success); box-shadow: 0 0 14px rgba(16,185,129,0.4); }
        .stage-dot.active{ background: var(--primary); border-color: var(--primary); box-shadow: 0 0 18px rgba(99,102,241,0.5); animation: pulse-stage 1.2s infinite; }
        .stage-dot.idle  { background: rgba(255,255,255,0.04); border-color: rgba(255,255,255,0.12); }
        @keyframes pulse-stage { 0%,100%{transform:scale(1)} 50%{transform:scale(1.08)} }
        .stage-label { font-size: 0.75rem; font-weight: 600; color: var(--muted); text-align: center; }
        .stage-arrow { font-size: 1.2rem; color: rgba(255,255,255,0.15); margin: 0 4px; align-self: flex-end; padding-bottom: 26px; }

        /* ── API ROUTES ── */
        .routes-section {
            width: 100%; max-width: 1100px;
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 2rem;
            margin-bottom: 2rem;
        }
        .route-item {
            display: flex; align-items: center; gap: 12px;
            padding: 0.8rem 0;
            border-bottom: 1px solid var(--border);
        }
        .route-item:last-child { border-bottom: none; }
        .method {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem; font-weight: 700;
            padding: 3px 10px; border-radius: 6px;
            background: rgba(16,185,129,0.15); color: var(--success);
            border: 1px solid rgba(16,185,129,0.3);
            min-width: 52px; text-align: center;
        }
        .route-path {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.85rem; color: #a5b4fc;
            min-width: 220px;
        }
        .route-desc { font-size: 0.83rem; color: var(--muted); }

        /* ── FOOTER ── */
        footer {
            width: 100%; max-width: 1100px;
            text-align: center;
            font-size: 0.8rem; color: var(--muted);
            padding-top: 1rem;
            border-top: 1px solid var(--border);
        }
        footer span { color: var(--primary); }
    </style>
</head>
<body>

    <header>
        <div class="logo">🚀</div>
        <div class="header-text">
            <h1>DevOps Demo App</h1>
            <p>Self-Healing Pipeline · patil612/demoappdev</p>
        </div>
        <div class="status-pill">
            <div class="dot"></div>
            LIVE &amp; HEALTHY
        </div>
    </header>

    <div class="hero">
        <div class="hero-badge">⚡ Self-Healing DevOps</div>
        <h2>Pipeline Demo<br>Application</h2>
        <p>A fully containerized Flask web app designed to work seamlessly with the Jenkins self-healing CI/CD pipeline. Automatically recovers from failures using Ansible playbooks.</p>
    </div>

    <div class="cards">
        <div class="card">
            <div class="card-icon icon-blue">🐳</div>
            <h3>Dockerized</h3>
            <p>Runs in a lightweight Python 3.9 container. Builds in under 30 seconds from a clean image pull.</p>
        </div>
        <div class="card">
            <div class="card-icon icon-green">❤️</div>
            <h3>Health Checked</h3>
            <p>Exposes a <code style="color:#a5b4fc;font-family:monospace">/</code> health endpoint that Jenkins polls to verify successful deployment.</p>
        </div>
        <div class="card">
            <div class="card-icon icon-amber">🔧</div>
            <h3>Self-Healing</h3>
            <p>When a build fails, Jenkins triggers Ansible to automatically roll back to the last stable container image.</p>
        </div>
        <div class="card">
            <div class="card-icon icon-red">💥</div>
            <h3>Failure Simulation</h3>
            <p>Built-in routes to simulate crashes, latency spikes, and missing dependencies for testing the healing system.</p>
        </div>
    </div>

    <div class="pipeline-section">
        <div class="section-title">🔁 Jenkins Pipeline Stages</div>
        <div class="stages">
            <div class="stage">
                <div class="stage-dot done">✓</div>
                <div class="stage-label">Setup</div>
            </div>
            <div class="stage-arrow">›</div>
            <div class="stage">
                <div class="stage-dot done">🔍</div>
                <div class="stage-label">Security Scan</div>
            </div>
            <div class="stage-arrow">›</div>
            <div class="stage">
                <div class="stage-dot done">🔨</div>
                <div class="stage-label">Build</div>
            </div>
            <div class="stage-arrow">›</div>
            <div class="stage">
                <div class="stage-dot done">🚢</div>
                <div class="stage-label">Deploy</div>
            </div>
            <div class="stage-arrow">›</div>
            <div class="stage">
                <div class="stage-dot active">🧪</div>
                <div class="stage-label">Health Check</div>
            </div>
            <div class="stage-arrow">›</div>
            <div class="stage">
                <div class="stage-dot idle">🎉</div>
                <div class="stage-label">Success</div>
            </div>
        </div>
    </div>

    <div class="routes-section">
        <div class="section-title">🌐 Available API Routes</div>
        <div class="route-item">
            <span class="method">GET</span>
            <span class="route-path">/</span>
            <span class="route-desc">Health check endpoint — returns JSON status. Used by Jenkins pipeline.</span>
        </div>
        <div class="route-item">
            <span class="method">GET</span>
            <span class="route-path">/info</span>
            <span class="route-desc">Returns app metadata: version, environment, uptime.</span>
        </div>
        <div class="route-item">
            <span class="method">GET</span>
            <span class="route-path">/simulate/crash</span>
            <span class="route-desc">Simulates a fatal crash to trigger self-healing flow.</span>
        </div>
        <div class="route-item">
            <span class="method">GET</span>
            <span class="route-path">/simulate/latency</span>
            <span class="route-desc">Simulates high latency (10s delay) to test anomaly detection.</span>
        </div>
        <div class="route-item">
            <span class="method">GET</span>
            <span class="route-path">/simulate/missing_dep</span>
            <span class="route-desc">Simulates a missing Python module import error.</span>
        </div>
    </div>

    <footer>
        Built for <span>Self-Healing DevOps Pipeline</span> · patil612/demoappdev · Flask + Docker + Jenkins + Ansible
    </footer>

</body>
</html>
"""

START_TIME = time.time()

@app.route('/')
def health_check():
    """Primary health check endpoint — Jenkins polls this to verify deployment."""
    return render_template_string(HTML_PAGE), 200

@app.route('/health')
def health_json():
    """JSON health endpoint for automated checks."""
    return jsonify({
        "status": "healthy",
        "message": "App is running smoothly",
        "uptime_seconds": round(time.time() - START_TIME, 1)
    }), 200

@app.route('/info')
def info():
    """Returns app metadata."""
    return jsonify({
        "app": "demoappdev",
        "version": "1.0.0",
        "repo": "https://github.com/patil612/demoappdev",
        "environment": os.environ.get("FLASK_ENV", "production"),
        "uptime_seconds": round(time.time() - START_TIME, 1),
        "status": "healthy"
    }), 200

@app.route('/simulate/crash')
def simulate_crash():
    """Simulate a critical failure to trigger self-healing."""
    print("CRITICAL: Application crashing due to simulated unrecoverable error!", file=sys.stderr)
    os._exit(1)

@app.route('/simulate/latency')
def simulate_latency():
    """Simulate high latency / hanging process."""
    print("WARNING: endpoint experiencing high latency...", file=sys.stderr)
    time.sleep(10)
    return jsonify({"status": "degraded", "message": "Response delayed by 10s"}), 200

@app.route('/simulate/missing_dep')
def simulate_missing_dep():
    """Simulate a missing dependency error."""
    try:
        import non_existent_module  # noqa
    except ImportError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return jsonify({"error": str(e), "status": "failed"}), 500
    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
