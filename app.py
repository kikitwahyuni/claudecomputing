"""AI Studio (versi Groq) - backend Flask yang menjembatani frontend dengan Groq API."""
import base64
import os
import re

import groq
from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv(override=True)  # .env diutamakan di atas variabel sistem

API_KEY = (os.getenv("GROQ_API_KEY") or "").strip().strip('"').strip("'")
if not API_KEY.startswith("gsk_"):
    raise SystemExit("GROQ_API_KEY belum diisi dengan benar di file .env (harus diawali gsk_)")

app = Flask(__name__, static_folder="static", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

client = groq.Groq(api_key=API_KEY)

# Nama model bisa diganti lewat .env. Daftar terbaru: https://console.groq.com/docs/models
MODELS = {
    "quick": os.getenv("MODEL_QUICK", "openai/gpt-oss-20b"),
    "default": os.getenv("MODEL_DEFAULT", "openai/gpt-oss-120b"),
    "complex": os.getenv("MODEL_COMPLEX", "openai/gpt-oss-120b"),
}
VISION_MODEL = os.getenv("MODEL_VISION", "qwen/qwen3.8-27b")
IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_BYTES = 12 * 1024 * 1024  # batas Groq untuk request bergambar: 20 MB


def ask(model, messages, max_tokens, effort="low"):
    """Panggil Groq. Model gpt-oss berpikir dulu, jadi effort dibuat rendah agar cepat."""
    extra = {"reasoning_effort": effort} if model.startswith("openai/gpt-oss") else None
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        max_completion_tokens=max_tokens,
        extra_body=extra,
    )
    text = resp.choices[0].message.content or ""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def clean_messages(raw):
    if not isinstance(raw, list) or not raw:
        raise ValueError("messages kosong")
    out = []
    for m in raw[-20:]:
        role, content = m.get("role"), m.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            raise ValueError("format messages salah")
        out.append({"role": role, "content": content[:20000]})
    if out[-1]["role"] != "user":
        raise ValueError("pesan terakhir harus dari user")
    return out


@app.errorhandler(groq.AuthenticationError)
def on_auth(_):
    return jsonify(error="API key ditolak. Cek GROQ_API_KEY di file .env, lalu restart server."), 401


@app.errorhandler(groq.RateLimitError)
def on_rate_limit(_):
    return jsonify(error="Terlalu banyak permintaan, coba lagi sebentar."), 429


@app.errorhandler(groq.APIError)
def on_api_error(e):
    return jsonify(error=f"Error API: {getattr(e, 'message', str(e))}"), 502


@app.errorhandler(ValueError)
def on_value_error(e):
    return jsonify(error=str(e)), 400


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.post("/api/llm")
def llm():
    """Chat, terjemah, teks->gambar (SVG), ringkas."""
    data = request.get_json(force=True, silent=True) or {}
    messages = clean_messages(data.get("messages"))
    tier = data.get("tier") if data.get("tier") in MODELS else "default"
    text = ask(MODELS[tier], messages, 8000 if tier == "complex" else 4000,
               "medium" if tier == "complex" else "low")
    return jsonify(text=text)


@app.post("/api/vision")
def vision():
    """Gambar -> teks (OCR/deskripsi) dan auto caption."""
    file = request.files.get("image")
    prompt = (request.form.get("prompt") or "").strip()
    if not file or not prompt:
        raise ValueError("gambar dan prompt wajib diisi")
    if file.mimetype not in IMAGE_TYPES:
        raise ValueError("format gambar harus JPG, PNG, GIF, atau WebP")
    raw = file.read()
    if len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("gambar terlalu besar, maksimal 12 MB")
    b64 = base64.standard_b64encode(raw).decode()
    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": prompt[:4000]},
            {"type": "image_url", "image_url": {"url": f"data:{file.mimetype};base64,{b64}"}},
        ],
    }]
    return jsonify(text=ask(VISION_MODEL, messages, 4000))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)