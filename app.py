import base64
import io

import qrcode
from flask import Flask, render_template, request
from qrcode.constants import ERROR_CORRECT_M

app = Flask(__name__)

INVALID_CHARS = '<>:"/\\|?*'


def generate_qr(data: str) -> bytes:
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    qr_b64 = None
    url = ""
    name = ""

    if request.method == "POST":
        url = request.form.get("url", "").strip()
        name = request.form.get("name", "").strip()

        if not url:
            error = "URL cannot be empty."
        elif not url.startswith(("http://", "https://")):
            error = "URL must start with http:// or https://"
        elif any(ch in name for ch in INVALID_CHARS):
            error = "Name contains invalid characters."
        else:
            png_bytes = generate_qr(url)
            qr_b64 = base64.b64encode(png_bytes).decode("utf-8")

    filename = f"{name or 'qrcode'}.png"
    return render_template(
        "index.html",
        error=error,
        qr_b64=qr_b64,
        url=url,
        name=name,
        filename=filename,
    )


if __name__ == "__main__":
    app.run(debug=True)