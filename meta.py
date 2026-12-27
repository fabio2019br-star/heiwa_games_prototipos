import os, json, re

BASE = "/home/neo/dev/suport/games/heiwa_games_prototipos/templates/jogos"

# Regras: (categoria, [palavras-chave no nome do arquivo em minúsculas])
RULES = [
    ("Drones & UAV", ["drone", "uav", "vtol", "enxame", "lidar", "casuir", "fpv", "quadricoptero", "intercept"]),
    ("Táticos & Militares", ["isr", "tatico", "tactical", "c-uas", "lattice", "militar", "defense", "argos", "radar", "jpda", "kalman", "pelennor", "helm", "isengard", "thermopylae", "alliance", "ring", "recon", "black recon", "d-day", "omaha"]),
    ("Robótica", ["robo", "robot", "garra", "doc ock", "komodo", "quadrupede", "walker", "hypr", "articulado", "ugv", "rover"]),
    ("Simuladores 3D", ["simulador 3d", "simulador_3d", "simulador-3d", "simulador 4d", "simulacao 3d", "simulação 3d", "3dgs", "gaussian", "pointcloud", "slam", "maquete", "visualizador 3d", "estação 18", "laboratório noturno", "lunar base", "refinaria", "show de drones", "cubo cascata", "big bang", "tornado", "fractal"]),
    ("Simuladores de Apps", ["whatsapp", "instagram", "telegram", "orkut", "msn", "gmail", "facebook", "ifood", "google meet", "netscape", "icq", "discador", "browser", "chatbot", "email", "app de", "clone do", "simulador_do_", "simulador do"]),
    ("Editores & Ferramentas", ["editor", "studio", "devkit", "pixelforge", "pixel art", "nle", "manga", "ikebana", "origami", "gpx", "kml", "ipcalc", "nmap", "wireshark", "swagger", "sqlserver", "wso2", "sap", "sata", "python", "java", "qgis", "blender", "audacity", "clipper", "code", "html", "mermaid", "tron", "slides", "pdf", "kb", "pc", "hp", "rs", "us", "uss", "tech", "wifi", "buganizer", "saveclip", "llm", "extension", "analyzer", "retro disk"]),
    ("Educação & Kids", ["crianc", "kids", "infantil", "alfabetiz", "matemática", "matematica", "libras", "tabuada", "inglês", "ingles", "portugues", "português", "verbos", "conjugacoes", "formulas", "equations", "aprendiz", "escola", "profissões", "profissoes", "emergência", "emergencia", "vacinas", "escudo", "moedinha", "financeira", "learning", "literacy", "arithmetic", "quest", "turma", "línguas", "linguas", "janken", "pausa ativa", "plastico bolha", "sensorial"]),
    ("Puzzle & Palavras", ["cruzad", "crossword", "hnefatafl", "xadrez", "dominó", "domino", "puzzle", "ludo", "minesweeper", "gemsolitaire", "pegavareta", "pega vareta", "super trunfo", "barraca", "baldinho", "conchas", "malabares", "pescaria", "pulapirata", "rolima", "bolha", "pensebem", "kaban", "novel", "tarot", "dado", "magic"]),
    ("Arcade & Retro", ["pac_man", "pac man", "galaga", "donkeykong", "doom", "qbasic", "gorillas", "nibbles", "brick_game", "crt", "motion pong", "google_invaders", "enduro", "kart", "tuxracer", "tron", "war3", "warcraft", "unreal", "matrix", "solarsystem", "smallvile", "prince", "sando", "townbrush", "cybercop", "roblox", "wolverine", "xmen", "gi_joe", "gijoe", "gijoesis", "globalgamejam", "moto_lcd", "lcd", "robo_line", "subtick", "wipeout", "super", "teen", "pop", "natal", "easter", "calendario", "bussola", "mapa", "georgia", "capadocia", "fatamorgana", "hidro", "eolica", "motor", "canhao", "cavalinho", "carrinho", "parquinho", "pipas", "ioio", "pizza", "guitarra", "violao", "piano", "partituras", "radio", "som", "audio"]),
    ("Espaço & Astronomia", ["asteroid", "bigbang", "big bang", "solarsystem", "solar", "lunar", "cometas", "hubble", "halley", "atlas", "2024 yr4", "gravitational", "espaço", "espaco", "suncatcher", "jepa", "storm"]),
    ("Monumentos & Arquitetura", ["taj mahal", "cristo redentor", "gizé", "gize", "pirâmides", "piramides", "roma", "templários", "templarios", "saladino", "hercules", "hércules", "viking", "nordem", "jultomte", "noruega", "geórgia", "georgia", "sverd", "baru bali", "índia", "india", "capadocia", "maquete", "arquitetura", "engenharia", "monument", "particulas", "partículas", "portal", "lótus", "lotus", "quadro mágico", "quadro magico"]),
    ("Jogos 3D (Ação/Aventura)", ["3d", "aventura", "batalha", "combate", "guardião", "guardiao", "saga", "ordem", "cruzados", "ascensão", "ascensao", "abismo", "dogfight", "kombat", "arena", "arena", "mistério", "misterio", "hotel", "pet shop", "jardim", "zombies", "surf", "ondas", "pesca", "peixe", "escova", "hero", "feiticeiro", "oblo", "fire", "ice", "arcade multiverso", "arcade trio", "pinball", "sinuca", "totó", "toto", "futebol", "botão", "botao", "paraná", "parana"]),
    ("Corridas & Veículos", ["racer", "corrida", "pitstop", "f1", "senna", "interlagos", "kart", "enduro", "moto", "triciclo", "carrinho", "veículo", "veiculo", "carpa", "motoniveladora", "guindaste", "equagril", "new holland", "bentley", "hex", "jet canyon", "alpine", "alpino"]),
    ("Música & Áudio", ["piano", "guitarra", "violao", "violão", "partituras", "radio", "rádio", "radio garden", "radinho", "morse", "sid", "rhythm", "turntable", "audacity", "clipper", "som", "audio", "mp3", "player"]),
    ("Física & Matemática", ["equations", "formulas", "fisica", "física", "matematica", "matemática", "gravidade", "gravitacional", "restitution", "ramp", "dropframe", "dynamics", "problem", "kalman", "filtro", "órbita", "orbita", "trajetória", "trajetoria"]),
    ("Clássicos & Simuladores de SO", ["windows 95", "win31", "icq", "msn", "netscape", "orkut", "getright", "palmos", "ipaq", "presario", "hp", "pc", "retro", "disk utilities", "nle", "vertical nle", "google docs", "googlesheet", "googlemaps", "google maps", "googledocs", "sistema hospitalar", "his", "benefícios", "beneficios", "crédito", "credito", "monitoramento"]),
]

def categorizar(nome_arquivo):
    low = nome_arquivo.lower()
    for cat, kws in RULES:
        for kw in kws:
            if kw in low:
                return cat
    return "Outros"

itens = []
for f in sorted(os.listdir(BASE)):
    if f.endswith(".html") and f != "index.html":
        nome = f[:-5].replace("_", " ").replace("-", " ").title()
        itens.append({
            "name": nome,
            "file": f,
            "category": categorizar(f)
        })

with open(os.path.join(BASE, "data.js"), "w", encoding="utf-8") as fp:
    fp.write("const JOGOS = " + json.dumps(itens, ensure_ascii=False, indent=2) + ";\n")

# Estatísticas
from collections import Counter
c = Counter(i["category"] for i in itens)
for cat, n in c.most_common():
    print(f"{n:3d}  {cat}")
