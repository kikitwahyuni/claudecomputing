# AI Studio

Aplikasi web AI serba bisa: Chatbot LLM, Suara ke Teks, Teks ke Suara, Terjemah multi bahasa,
Gambar ke Teks (OCR), Teks ke Gambar (SVG), Auto Caption, dan Ringkas/Perbaiki teks.

## Struktur folder
```
ai-studio/
├── app.py             # backend Flask (endpoint /api/llm dan /api/vision)
├── requirements.txt   # dependensi Python
├── .env.example       # contoh konfigurasi (salin jadi .env)
├── .gitignore
├── README.md
└── static/
    └── index.html     # seluruh frontend (HTML + CSS + JS)
```

## Cara menjalankan
1. Pastikan Python 3.10+ terpasang.
2. Buat API key di https://console.anthropic.com lalu simpan.
3. Di dalam folder ini jalankan:
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
# edit .env, isi ANTHROPIC_API_KEY
python app.py
```
4. Buka http://127.0.0.1:5000

## Fitur dan teknologinya
| Fitur | Teknologi |
|---|---|
| Chatbot, Terjemah, Ringkas | Claude API lewat `/api/llm` |
| Gambar ke Teks, Auto Caption | Claude vision lewat `/api/vision` |
| Teks ke Gambar | Claude menulis kode SVG (model tier complex) |
| Suara ke Teks | Web Speech API browser (disarankan Chrome) |
| Teks ke Suara | Web Speech Synthesis browser |

## Ide pengembangan
- Streaming jawaban chat (SSE) agar teks muncul bertahap
- Simpan riwayat chat ke SQLite
- Login pengguna dan batas pemakaian
- Ganti Teks ke Gambar dengan API generator gambar fotorealistik
- Whisper atau API speech-to-text server-side untuk akurasi lebih tinggi
