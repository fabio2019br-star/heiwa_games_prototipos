import os
import re
import requests  # pip install requests (já vem no PythonAnywhere)
UPLOAD_TOKEN = "your_upload_token_is_here"

from flask import Flask, send_from_directory, render_template

app = Flask(__name__)


BASE_DIR = "/home/heiwa2026/mysite"
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
AUDIO_DIR = os.path.join(BASE_DIR, "static", "audio")
VIDEO_DIR = os.path.join(BASE_DIR, "static", "video")
JOGOS_DIR = os.path.join(TEMPLATES_DIR, "jogos")

# Quantos jogos mais recentes ganham o selo NEW
NEW_LIMIT = 5

# Vídeo padrão quando o jogo não tem vídeo mapeado
DEFAULT_VIDEO = "nintendo.mp4"

# Mapeamento: arquivo .html do jogo -> vídeo em /static/video/
VIDEO_MAP = {
    "sid_wizard_rhythm.html": "dance.mp4",
    "simulador_de_voo_3d_sobre_a_cidade.html": "super.mp4",
    "cybercop_batalha_3d.html": "cyber.mp4",
    "super.html": "supermaquina.mp4",
    "doom_e1m1.html": "doom2.mp4",
    "pac_man_arcade.html": "monalisa.mp4",
    "google_invaders.html": "hi.mp4",
    "brick_game_e23.html": "she.mp4",
    "metro_neon_sp.html": "vikings.mp4",
    "argos_defense.html": "nintendo.mp4",
    "robo_line_gp.html": "matheus.mp4",
    "excursoes_vale_silicio.html": "DeusEhMaior.mp4",
    "gemsolitaire_win31.html": "nintendo.mp4",
    "qbasic_gorillas.html": "nintendo.mp4",
    "qbasic_nibbles.html": "nintendo.mp4",
    "minesweeper_win31_3d.html": "nintendo.mp4",
    "moto_lcd_gp.html": "nintendo.mp4",
    "roblox_3d_saber_combo.html": "lucy.mp4",
    "easter_eggs_office.html": "mae.mp4",
    "xadrez_tatico.html": "rings.mp4",
}


def _humanize(nome):
    return re.sub(r'[_-]+', ' ', nome).strip().title()


def _extract_meta(html_path):
    titulo = descricao = None
    try:
        with open(html_path, 'r', encoding='utf-8', errors='ignore') as f:
            head = f.read(6000)
        m = re.search(r'<title[^>]*>(.*?)</title>', head, re.I | re.S)
        if m:
            titulo = re.sub(r'\s+', ' ', m.group(1)).strip()
        m = re.search(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']',
            head, re.I
        )
        if not m:
            m = re.search(
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']',
                head, re.I
            )
        if m:
            descricao = m.group(1).strip()
    except Exception:
        pass
    return titulo, descricao


def listar_jogos():
    if not os.path.isdir(JOGOS_DIR):
        return []

    videos = set()
    if os.path.isdir(VIDEO_DIR):
        videos = {f.lower(): f for f in os.listdir(VIDEO_DIR) if f.lower().endswith('.mp4')}

    # 1) coleta todos os html com data de modificação
    arquivos = []
    for f in os.listdir(JOGOS_DIR):
        if not f.endswith('.html'):
            continue
        full = os.path.join(JOGOS_DIR, f)
        try:
            mtime = os.path.getmtime(full)
        except OSError:
            mtime = 0
        arquivos.append((mtime, f, full))

    # 2) ordena do mais novo para o mais antigo
    arquivos.sort(key=lambda x: x[0], reverse=True)

    jogos = []
    for idx, (mtime, f, full) in enumerate(arquivos):
        base = f[:-5]
        titulo, descricao = _extract_meta(full)

        # vídeo mapeado manualmente
        video = VIDEO_MAP.get(f)

        # tenta pelo nome do arquivo
        if not video:
            for cand in (f"{base}.mp4", f"{base.replace('_', '')}.mp4"):
                if cand.lower() in videos:
                    video = videos[cand.lower()]
                    break

        # fallback: nintendo.mp4 (se existir na pasta)
        if not video:
            if DEFAULT_VIDEO.lower() in videos:
                video = videos[DEFAULT_VIDEO.lower()]
            else:
                video = DEFAULT_VIDEO if os.path.isfile(os.path.join(VIDEO_DIR, DEFAULT_VIDEO)) else ""

        jogos.append({
            'arquivo': f,
            'nome': titulo or _humanize(base),
            'descricao': descricao or f"Jogo { _humanize(base) } — clique para jogar.",
            'tag': _humanize(base).split()[0] + " • Arcade",
            'video': video or "",
            'icon': "🕹️",
            'is_new': idx < NEW_LIMIT,          # <-- selo NEW
            'mtime': mtime,
        })
    return jogos


# ====================== UPLOAD ======================
@app.route('/up', methods=['GET', 'POST'])
def upload_page():
    from flask import request
    erro = None
    salvo = None

    if request.method == 'POST':
        token = (request.form.get('token') or '').strip()
        if token != UPLOAD_TOKEN:
            erro = "Token inválido. Acesso negado."
        else:
            modo = request.form.get('modo')  # 'codigo' ou 'arquivo'

            if modo == 'codigo':
                nome = (request.form.get('nome') or '').strip()
                conteudo = request.form.get('codigo') or ''
                if not nome:
                    erro = "Dê um nome ao arquivo (ex: jogonovo01.html)."
                elif not conteudo.strip():
                    erro = "Cole o código HTML do jogo."
                else:
                    salvo = _salvar_jogo(nome, conteudo)

            elif modo == 'arquivo':
                arq = request.files.get('arquivo')
                if not arq or not arq.filename:
                    erro = "Escolha um arquivo .html."
                elif not arq.filename.lower().endswith('.html'):
                    erro = "O arquivo precisa ser .html"
                else:
                    conteudo = arq.read().decode('utf-8', errors='ignore')
                    salvo = _salvar_jogo(arq.filename, conteudo)

            else:
                erro = "Modo inválido."

    return render_template('up.html', erro=erro, salvo=salvo,
                           jogos=listar_jogos()[:NEW_LIMIT])


def _salvar_jogo(nome, conteudo):
    """Salva um html em templates/jogos/. Retorna o nome final."""
    nome = os.path.basename(nome).strip()
    if not nome.lower().endswith('.html'):
        nome += '.html'
    os.makedirs(JOGOS_DIR, exist_ok=True)
    destino = os.path.join(JOGOS_DIR, nome)
    with open(destino, 'w', encoding='utf-8') as f:
        f.write(conteudo)
    return nome

@app.route('/')
@app.route('/menu')
def menu():
    return render_template('menu.html', jogos=listar_jogos())


@app.route('/jogos/<path:filename>')
def jogo(filename):
    if not filename.lower().endswith('.html'):
        candidato = filename + '.html'
        if os.path.isfile(os.path.join(JOGOS_DIR, candidato)):
            filename = candidato
    return send_from_directory(JOGOS_DIR, filename)

@app.route("/audio/<path:filename>")
def serve_audio(filename):
    return send_from_directory(AUDIO_DIR, filename)


@app.route("/<path:path>")
def fallback(path):
    full = os.path.join(TEMPLATES_DIR, path)
    if os.path.isfile(full):
        return send_from_directory(TEMPLATES_DIR, full)
    return render_template('menu.html', jogos=listar_jogos())


if __name__ == "__main__":
    app.run()
