import io
import base64
from flask import Flask, render_template_string, request, send_file
import qrcode

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QuickQR - Free Instant QR Code Generator</title>
    <script src="https://tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col items-center justify-center p-4">

    <div class="max-w-md w-full bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl">
        <h1 class="text-2xl font-bold text-amber-400 text-center">QuickQR Generator</h1>
        <p class="text-slate-400 text-sm text-center mt-1">Create instant, high-res QR codes for free</p>

        <form method="POST" class="mt-6 space-y-4">
            <input type="text" name="data" required placeholder="Paste URL or text here..."
                   value="{{ data or '' }}"
                   class="w-full px-4 py-3 rounded-lg bg-slate-800 border border-slate-700 focus:outline-none focus:border-amber-400 text-white">
            <button type="submit"
                    class="w-full py-3 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded-lg transition">
                Generate QR Code
            </button>
        </form>

        {% if qr_image %}
        <div class="mt-8 flex flex-col items-center bg-slate-800 p-6 rounded-xl">
            <img src="data:image/png;base64,{{ qr_image }}" alt="QR Code" class="w-48 h-48 rounded-lg bg-white p-2">
            <a href="/download?data={{ data }}"
               class="mt-4 px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold rounded-lg text-sm transition">
                Download PNG
            </a>
        </div>
        {% endif %}
    </div>

    <footer class="mt-8 text-slate-500 text-xs">
        Built with Python & Flask
    </footer>
</body>
</html>
"""

def generate_qr_bytes(data):
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@app.route("/", methods=["GET", "POST"])
def home():
    qr_image = None
    data = ""
    if request.method == "POST":
        data = request.form.get("data", "").strip()
        if data:
            buf = generate_qr_bytes(data)
            qr_image = base64.b64encode(buf.getvalue()).decode("utf-8")
    return render_template_string(HTML_TEMPLATE, qr_image=qr_image, data=data)

@app.route("/download")
def download():
    data = request.args.get("data", "https://example.com")
    buf = generate_qr_bytes(data)
    return send_file(buf, mimetype="image/png", as_attachment=True, download_name="qrcode.png")

if __name__ == "__main__":
    app.run(debug=False)

