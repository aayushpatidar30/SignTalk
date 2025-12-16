const video = document.getElementById("video");
const gestureEl = document.getElementById("gesture");
const sentenceEl = document.getElementById("sentence");
const bufferEl = document.getElementById("buffer");
const statusEl = document.getElementById("backendStatus");

const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const resetBtn = document.getElementById("resetBtn");
const generateBtn = document.getElementById("generateBtn");

let gestureBuffer = [];
let detectionRunning = false;

let lastGesture = "";
let lastGestureTime = 0;
const BACKEND_URL = "http://127.0.0.1:5000";

// ------------------------------------
async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
    } catch (err) {
        console.error("Camera Error:", err);
    }
}

// ------------------------------------
function captureFrame() {
    const canvas = document.createElement("canvas");
    canvas.width = 480;
    canvas.height = 360;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL("image/png");
}

// ------------------------------------
async function detectionLoop() {
    if (!detectionRunning) return;

    const frame = captureFrame();

    try {
        const res = await fetch(`${BACKEND_URL}/detect`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ image: frame })
        });

        const data = await res.json();
        const g = data.gesture;

        gestureEl.textContent = g;

        if (g !== "unknown" && g !== "none") {
            if (g !== lastGesture || Date.now() - lastGestureTime > 1200) {
                gestureBuffer.push(g);
                bufferEl.textContent = gestureBuffer.join(", ");
                lastGesture = g;
                lastGestureTime = Date.now();
            }
        }

    } catch (e) {
        statusEl.textContent = "Backend error";
    }

    setTimeout(detectionLoop, 800);
}

// ------------------------------------
generateBtn.onclick = async () => {
    try {
        const res = await fetch(`${BACKEND_URL}/generate_sentence`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ gestures: gestureBuffer })
        });

        const data = await res.json();
        sentenceEl.textContent = data.sentence;

    } catch (e) {
        sentenceEl.textContent = "Error generating sentence";
    }
};

// ------------------------------------
resetBtn.onclick = () => {
    gestureBuffer = [];
    bufferEl.textContent = "–";
    sentenceEl.textContent = "–";
};

// ------------------------------------
startBtn.onclick = () => { detectionRunning = true; detectionLoop(); };
stopBtn.onclick = () => { detectionRunning = false; };

// ------------------------------------
startCamera();
