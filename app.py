import io
import base64
from urllib.parse import quote
from flask import Flask, render_template_string, request, send_file
import qrcode

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QuickQR Studio - Custom Link & Wi-Fi QR Generator</title>
    <script src="https://tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col items-center justify-center p-4">

    <div class="max-w-lg w-full bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl">
        <div class="text-center">
            <span class="px-3 py-1 text-xs font-semibold uppercase tracking-wider bg-amber-500/10 text-amber-400 rounded-full border border-amber-500/20">
                Free QR Studio
            </span>
            <h1 class="text-2xl sm:text-3xl font-bold text-white mt-3">QuickQR Generator</h1>
            <p class="text-slate-400 text-sm mt-1">Create custom-colored Link & Wi-Fi QR codes instantly</p>
        </div>

        <div class="grid grid-cols-2 gap-2 bg-slate-950 p-1.5 rounded-xl mt-6 border border-slate-800">
            <button type="button" onclick="switchMode('url')" id="tab-url"
                    class="py-2 text-sm font-semibold rounded-lg transition {{ 'bg-amber-500 text-slate-950' if mode == 'url' else 'text-slate-400 hover:text-white' }}">
                Link / Text
            </button>
            <button type="button" onclick="switchMode('wifi')" id="tab-wifi"
                    class="py-2 text-sm font-semibold rounded-lg transition {{ 'bg-amber-500 text-slate-950' if mode == 'wifi' else 'text-slate-400 hover:text-white' }}">
                Wi-Fi Login
            </button>
        </div>

        <form method="POST" class="mt-6 space-y-4">
            <input type="hidden" name="mode" id="mode-input" value="{{ mode }}">

            <div id="section-url" class="{{ 'hidden' if mode == 'wifi' else '' }}">
                <label class="block text-xs font-medium text-slate-400 mb-1.5">Website URL or Text</label>
                <input type="text" name="data" placeholder="https://yourwebsite.com or any message..."
                       value="{{ data or '' }}"
                       class="w-full px-4 py-3 rounded-lg bg-slate-800 border border-slate-700 focus:outline-none focus:border-amber-400 text-white">
            </div>

            <div id="section-wifi" class="space-y-3 {{ 'hidden' if mode != 'wifi' else '' }}">
                <div>
                    <label class="block text-xs font-medium text-slate-400 mb-1.5">Wi-Fi Network Name (SSID)</label>
                    <input type="text" name="ssid" placeholder="e.g., Home_WiFi_5G"
                           value="{{ ssid or '' }}"
                           class="w-full px-4 py-2.5 rounded-lg bg-slate-800 border border-slate-700 focus:outline-none focus:border-amber-400 text-white">
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                        <label class="block text-xs font-medium text-slate-400 mb-1.5">Password</label>
                        <input type="text" name="password" placeholder="Wi-Fi password"
                               value="{{ password or '' }}"
                               class="w-full px-4 py-2.5 rounded-lg bg-slate-800 border border-slate-700 focus:outline-none focus:border-amber-400 text-white">
                    </div>
                    <div>
                        <label class="block text-xs font-medium text-slate-400 mb-1.5">Security</label>
                        <select name="security"
                                class="w-full px-4 py-2.5 rounded-lg bg-slate-800 border border-slate-700 focus:outline-none focus:border-amber-400 text-white">
                            <option value="WPA" {{ 'selected' if security == 'WPA' else '' }}>WPA/WPA2</option>
                            <option value="WEP" {{ 'selected' if security == 'WEP' else '' }}>WEP</option>
                            <option value="nopass" {{ 'selected' if security == 'nopass' else '' }}>No Password</option>
                        </select>
                    </div>
                </div>
            </div>

            <div class="grid grid-cols-2 gap-3 pt-1">
                <div class="bg-slate-800/70 border border-slate-700/80 p-3 rounded-lg flex items-center justify-between">
                    <span class="text-xs font-medium text-slate-300">QR Color</span>
                    <input type="color" name="fill_color" value="{{ fill_color }}"
                           class="w-8 h-8 rounded cursor-pointer bg-transparent border-0">
                </div>
                <div class="bg-slate-800/70 border border-slate-700/80 p-3 rounded-lg flex items-center justify-between">
                    <span class="text-xs font-medium text-slate-300">Background</span>
                    <input type="color" name="back_color" value="{{ back_color }}"
                           class="w-8 h-8 rounded cursor-pointer bg-transparent border-0">
                </div>
            </div>

            <button type="submit"
                    class="w-full py-3.5 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded-lg transition shadow-lg shadow-amber-500/20">
                Generate Custom QR Code
            </button>
        </form>

        {% if qr_image %}
        <div class="mt-8 flex flex-col items-center bg-slate-800/80 border border-slate-700 p-6 rounded-xl">
            <div class="p-3 rounded-xl shadow-md" style="background-color: {{ back_color }};">
                <img src="data:image/png;base64,{{ qr_image }}" alt="Generated QR Code" class="w-48 h-48">
            </div>
            <p class="text-xs text-slate-400 mt-3 text-center">
                {% if mode == 'wifi' %}
                    Scan with phone camera to join <strong class="text-slate-200">{{ ssid }}</strong>
                {% else %}
                    Scan to test your link or download high-res PNG
                {% endif %}
            </p>
            <a href="/download?payload={{ encoded_payload }}&fill={{ encoded_fill }}&back={{ encoded_back }}"
               class="mt-4 w-full text-center px-5 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-lg text-sm transition">
                Download High-Res PNG
            </a>
        </div>
        {% endif %}
    </div>

    <footer class="mt-8 text-center text-slate-500 text-xs space-y-1">
        <p>Built by <a href="https://sagaradhikari016.com.np" target="_blank" class="text-amber-400 hover:underline font-medium">Sagar Adhikari</a></p>
        <p class="text-slate-600">Powered by Python & Flask</p>
    </footer>

    <script>
        function switchMode(selected) {
            document.getElementById('mode-input').value = selected;
            const isWifi = selected === 'wifi';
            document.getElementById('section-url').classList.toggle('hidden', isWifi);
            document.getElementById('section-wifi').classList.toggle('hidden', !isWifi);
            const tabUrl = document.getElementById('tab-url');
            const tabWifi = document.getElementById('tab-wifi');
            if (isWifi) {
                tabWifi.className = "py-2 text-sm font-semibold rounded-lg transition bg-amber-500 text-slate-950";
                tabUrl.className = "py-2 text-sm font-semibold rounded-lg transition text-slate-400 hover:text-white";
            } else {
                tabUrl.className = "py-2 text-sm font-semibold rounded-lg transition bg-amber-500 text-slate-950";
                tabWifi.className = "py-2 text-sm font-semibold rounded-lg transition text-slate-400 hover:text-white";
            }
        }
    </script>
</body>
</html>
"""

def generate_qr_bytes(payload, fill_color="#000000", back_color="#ffffff"):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=2,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@app.route("/", methods=["GET", "POST"])
def home():
    qr_image = None
    mode = "url"
    data = ""
    ssid = ""
    password = ""
    security = "WPA"
    fill_color = "#0f172a"
    back_color = "#ffffff"
    payload = ""

    if request.method == "POST":
        mode = request.form.get("mode", "url")
        fill_color = request.form.get("fill_color", "#0f172a")
        back_color = request.form.get("back_color", "#ffffff")

        if mode == "wifi":
            ssid = request.form.get("ssid", "").strip()
            password = request.form.get("password", "").strip()
            security = request.form.get("security", "WPA")
            if ssid:
                payload = f"WIFI:T:{security};S:{ssid};P:{password};;"
        else:
            data = request.form.get("data", "").strip()
            payload = data

        if payload:
            buf = generate_qr_bytes(payload, fill_color, back_color)
            qr_image = base64.b64encode(buf.getvalue()).decode("utf-8")

    return render_template_string(
        HTML_TEMPLATE,
        qr_image=qr_image,
        mode=mode,
        data=data,
        ssid=ssid,
        password=password,
        security=security,
        fill_color=fill_color,
        back_color=back_color,
        encoded_payload=quote(payload),
        encoded_fill=quote(fill_color),
        encoded_back=quote(back_color),
    )


@app.route("/download")
def download():
    payload = request.args.get("payload", "https://sagaradhikari016.com.np")
    fill_color = request.args.get("fill", "#000000")
    back_color = request.args.get("back", "#ffffff")
    buf = generate_qr_bytes(payload, fill_color, back_color)
    return send_file(buf, mimetype="image/png", as_attachment=True, download_name="quickqr-code.png")

if __name__ == "__main__":
    app.run(debug=False)
