from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.routes.text_route import router as text_router


app = FastAPI(
    title="Thai Text Checker API",
    version="1.0.0",
    description="API service for checking and correcting Thai text.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(text_router)


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """
    <!DOCTYPE html>
    <html lang="th">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Thai Text Checker API</title>
        <style>
            :root {
                color-scheme: light;
                --bg: #f6f1e8;
                --panel: #fffdf8;
                --line: #d8c9b5;
                --text: #1e1d1a;
                --muted: #6b655d;
                --accent: #9f3a22;
                --accent-strong: #7e2d19;
            }
            * { box-sizing: border-box; }
            body {
                margin: 0;
                font-family: Georgia, "Times New Roman", serif;
                background:
                    radial-gradient(circle at top right, rgba(159, 58, 34, 0.12), transparent 28%),
                    linear-gradient(180deg, #f7f1e7 0%, #f2e8d8 100%);
                color: var(--text);
            }
            .wrap {
                max-width: 960px;
                margin: 0 auto;
                padding: 32px 20px 48px;
            }
            .hero {
                display: grid;
                gap: 20px;
                margin-bottom: 24px;
            }
            h1 {
                margin: 0;
                font-size: clamp(2rem, 4vw, 3.4rem);
                line-height: 1;
                letter-spacing: -0.04em;
            }
            p {
                margin: 0;
                color: var(--muted);
                font-size: 1.02rem;
            }
            .links {
                display: flex;
                flex-wrap: wrap;
                gap: 10px;
            }
            .links a,
            button {
                border: 1px solid var(--line);
                background: var(--panel);
                color: var(--text);
                text-decoration: none;
                padding: 12px 16px;
                border-radius: 14px;
                font-size: 0.96rem;
                cursor: pointer;
                transition: transform 0.15s ease, border-color 0.15s ease;
            }
            button.primary {
                background: var(--accent);
                color: #fff;
                border-color: var(--accent);
            }
            .links a:hover,
            button:hover {
                transform: translateY(-1px);
                border-color: var(--accent-strong);
            }
            .card {
                background: rgba(255, 253, 248, 0.92);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(216, 201, 181, 0.9);
                border-radius: 24px;
                padding: 20px;
                box-shadow: 0 18px 40px rgba(76, 50, 24, 0.08);
            }
            .label {
                display: block;
                margin-bottom: 10px;
                font-weight: 700;
            }
            textarea {
                width: 100%;
                min-height: 180px;
                border: 1px solid var(--line);
                border-radius: 16px;
                padding: 16px;
                font: inherit;
                resize: vertical;
                background: #fff;
                color: var(--text);
            }
            .actions {
                display: flex;
                flex-wrap: wrap;
                gap: 12px;
                margin-top: 16px;
            }
            pre {
                margin: 0;
                white-space: pre-wrap;
                word-break: break-word;
                background: #231f1a;
                color: #f8efe2;
                border-radius: 18px;
                padding: 18px;
                overflow: auto;
                min-height: 220px;
            }
            .grid {
                display: grid;
                gap: 20px;
            }
            .hint {
                margin-top: 12px;
                font-size: 0.92rem;
                color: var(--muted);
            }
            @media (min-width: 860px) {
                .grid {
                    grid-template-columns: 1.1fr 0.9fr;
                }
            }
        </style>
    </head>
    <body>
        <main class="wrap">
            <section class="hero">
                <h1>Thai Text Checker API</h1>
                <p>ลองตรวจคำผิดภาษาไทยหรือแก้ข้อความอัตโนมัติจากหน้าเว็บนี้ได้ทันที และเปิด Swagger Docs เพื่อทดสอบ endpoint แบบเต็มได้ที่ /docs</p>
                <div class="links">
                    <a href="/docs" target="_blank" rel="noreferrer">Open API Docs</a>
                    <a href="/health" target="_blank" rel="noreferrer">Health Check</a>
                </div>
            </section>
            <section class="grid">
                <div class="card">
                    <label class="label" for="inputText">ข้อความภาษาไทย</label>
                    <textarea id="inputText">ภาษาไทนฃย และฉันเรียนที่มหาลัย รออนุมติอยู่</textarea>
                    <div class="actions">
                        <button class="primary" id="checkButton" type="button">ตรวจคำผิด</button>
                        <button id="correctButton" type="button">แก้ข้อความอัตโนมัติ</button>
                    </div>
                    <div class="hint">ปุ่มจะเรียก /api/check และ /api/correct ด้วย fetch จาก browser ตรงไปยัง service นี้</div>
                </div>
                <div class="card">
                    <label class="label" for="output">ผลลัพธ์ JSON</label>
                    <pre id="output">{\n  \"status\": \"ready\"\n}</pre>
                </div>
            </section>
        </main>
        <script>
            const input = document.getElementById('inputText');
            const output = document.getElementById('output');
            const checkButton = document.getElementById('checkButton');
            const correctButton = document.getElementById('correctButton');

            async function callApi(path) {
                output.textContent = 'Loading...';
                try {
                    const response = await fetch(path, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: input.value })
                    });
                    const data = await response.json();
                    output.textContent = JSON.stringify(data, null, 2);
                } catch (error) {
                    output.textContent = JSON.stringify({ error: String(error) }, null, 2);
                }
            }

            checkButton.addEventListener('click', function () {
                callApi('/api/check');
            });

            correctButton.addEventListener('click', function () {
                callApi('/api/correct');
            });
        </script>
    </body>
    </html>
    """


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}