import os
import base64
from flask import Flask, request, Response, jsonify
from flask_cors import CORS
import weasyprint

app = Flask(__name__)
CORS(app)

# Load fonts as base64 at startup
def load_b64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

FONTS = {}
LOGO_B64 = ""

def init_assets():
    global FONTS, LOGO_B64
    base = os.path.dirname(__file__)
    FONTS = {
        'light':   load_b64(os.path.join(base, 'fonts/SpaceGrotesk-Light.woff2')),
        'regular': load_b64(os.path.join(base, 'fonts/SpaceGrotesk-Regular.woff2')),
        'medium':  load_b64(os.path.join(base, 'fonts/SpaceGrotesk-Medium.woff2')),
        'bold':    load_b64(os.path.join(base, 'fonts/SpaceGrotesk-Bold.woff2')),
    }
    logo_path = os.path.join(base, 'assets/logo-venturo.webp')
    if os.path.exists(logo_path):
        LOGO_B64 = load_b64(logo_path)

def make_slide(s, logo_b64):
    dark = s.get('dark', True)
    show_logo = s.get('show_logo', False)

    bg = "#0D0D0B" if dark else "#F0EDE8"
    fg = "#F0EDE8" if dark else "#0D0D0B"
    accent = "#E1FF04" if dark else "#0D0D0B"
    num_color = "#E1FF04" if dark else "rgba(13,13,11,0.35)"

    logo_html = ""
    if show_logo and logo_b64:
        logo_filter = "invert(1)" if dark else "invert(0)"
        logo_html = f'<img src="data:image/webp;base64,{logo_b64}" class="logo" style="filter:{logo_filter};" alt="Venturo" />'

    titolo = s.get('titolo', '').upper()
    testo = s.get('testo', '').upper()
    num = s.get('slide', '')
    num_str = f"{int(num):02d}" if str(num).isdigit() else str(num)

    return f'''
    <div class="slide" style="background:{bg};">
        <div class="slide-content">
            <div class="num" style="color:{num_color};">{num_str}</div>
            <div class="titolo" style="color:{fg};">{titolo}</div>
            <div class="testo" style="color:{fg}; opacity:0.6;">{testo}</div>
        </div>
        <div class="bottom-bar">
            <div class="accent" style="background:{accent};"></div>
            <div class="logo-wrap">{logo_html}</div>
        </div>
    </div>
    '''

def build_html(slides, fonts, logo_b64):
    slides_html = ""
    for i, s in enumerate(slides):
        # Last slide always white for logo
        s['dark'] = (i % 2 == 0)
        s['show_logo'] = (i == len(slides) - 1)
        if s['show_logo']:
            s['dark'] = False
        slides_html += make_slide(s, logo_b64)

    return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    @font-face {{ font-family: 'Space Grotesk'; font-weight: 300; src: url('data:font/woff2;base64,{fonts["light"]}') format('woff2'); }}
    @font-face {{ font-family: 'Space Grotesk'; font-weight: 400; src: url('data:font/woff2;base64,{fonts["regular"]}') format('woff2'); }}
    @font-face {{ font-family: 'Space Grotesk'; font-weight: 500; src: url('data:font/woff2;base64,{fonts["medium"]}') format('woff2'); }}
    @font-face {{ font-family: 'Space Grotesk'; font-weight: 700; src: url('data:font/woff2;base64,{fonts["bold"]}') format('woff2'); }}

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}

    @page {{ size: 1080px 1080px; margin: 0; }}

    body {{ font-family: 'Space Grotesk', sans-serif; }}

    .slide {{
        width: 1080px;
        height: 1080px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        page-break-after: always;
        overflow: hidden;
    }}
    .slide:last-child {{ page-break-after: avoid; }}

    .slide-content {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
        padding: 80px 88px 72px 88px;
    }}

    .num {{
        font-size: 13px;
        font-weight: 500;
        letter-spacing: 0.28em;
        text-transform: uppercase;
        margin-bottom: 52px;
    }}

    .titolo {{
        font-size: 76px;
        font-weight: 700;
        line-height: 0.95;
        letter-spacing: -0.025em;
        text-transform: uppercase;
        margin-bottom: 36px;
    }}

    .testo {{
        font-size: 22px;
        font-weight: 400;
        line-height: 1.55;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        max-width: 680px;
    }}

    .bottom-bar {{
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        padding: 0 88px 64px 88px;
    }}

    .accent {{ width: 52px; height: 4px; }}

    .logo {{ height: 32px; width: auto; }}
</style>
</head>
<body>
{slides_html}
</body>
</html>'''

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'fonts': list(FONTS.keys()), 'logo': bool(LOGO_B64)})

@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    try:
        data = request.get_json()
        if not data or 'slides' not in data:
            return jsonify({'error': 'slides array required'}), 400

        slides = data['slides']
        if not isinstance(slides, list) or len(slides) == 0:
            return jsonify({'error': 'slides must be a non-empty array'}), 400

        html = build_html(slides, FONTS, LOGO_B64)
        pdf_bytes = weasyprint.HTML(string=html).write_pdf()

        return Response(
            pdf_bytes,
            mimetype='application/pdf',
            headers={'Content-Disposition': 'attachment; filename="venturo-carousel.pdf"'}
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    init_assets()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

# For gunicorn
init_assets()
