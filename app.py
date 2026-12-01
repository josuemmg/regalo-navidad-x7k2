import io, json, os, uuid, zipfile
from functools import wraps
from flask import Flask, Response, redirect, render_template, request, send_file

CLAVE = "amor2026"  # Clave del panel /admin (usuario: cualquiera). CÁMBIALA.
AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos.json")
FOTOS = os.path.join(AQUI, "static", "fotos")
MUSICA = os.path.join(AQUI, "static", "musica.mp3")
os.makedirs(FOTOS, exist_ok=True)
app = Flask(__name__)

DEFECTO = [
    (
        "¡Empezamos!",
        "Hoy abres tu primer regalo: un abrazo virtual de esos que no dejan respirar.",
        "🤗",
    ),
    (
        "Cupón de película",
        "Una noche de película que TÚ eliges, con palomitas. ",
        "🍿",
    ),
    (
        "Lo que más amo",
        "Amo tu risa y cómo haces que cualquier día malo se vuelva bueno.",
        "😍",
    ),
    (
        "Cupón de masajito",
        "Canjeable por un masaje de 10 minutos. Mis manos no son infinitas. 💆‍♀️",
        "💆‍♀️",
    ),
    (
        "Dato importante",
        "Si fueras galleta navideña, serías la que nadie quiere compartir. 🍪",
        "🍪",
    ),
    (
        "Nuestro recuerdo",
        "Uno de mis recuerdos favoritos contigo. Ojalá hagamos mil más.",
        "📸",
    ),
    ("Cupón de postre", "Hoy te invito a tu postre favorito. 🍰", "🍰"),
    ("Promesa", "Prometo escuchar tu historia favorita una vez más. 😂", "🤝"),
    (
        "Carta corta",
        "Gracias por quedarte y elegirme cada día. Eres mi mejor regalo.",
        "💌",
    ),
    (
        "Cupón de desayuno",
        "Desayuno sorpresa hecho por mí. Reclamos solo si no te gusta lo quemado. 🥞",
        "🥞",
    ),
    (
        "Reto navideño",
        "Mándame tu mejor cara de Grinch y te la cambio por un beso. 😝",
        "😝",
    ),
    ("Lo que sueño", "Sueño con viajes, risas y muchas navidades más a tu lado.", "✨"),
    ("Cupón VIP", "Hoy decides tú todo. Disfruta tu reinado, majestad. 👑", "👑"),
    (
        "Canción para ti",
        "Esta canción me recuerda a ti. Escúchala pensando en mí.",
        "🎵",
    ),
    (
        "Cupón de abrazos",
        "Vale por 5 abrazos de oso, cuando quieras y sin aviso. 🐻",
        "🐻",
    ),
    ("Adivina", "¿Lo más bonito del mundo está leyendo esto? Sí: tú.", "🥰"),
    (
        "Cita sorpresa",
        "Pronto tendremos una cita sorpresa. Te vas a divertir. 😉",
        "🌹",
    ),
    ("Gracias", "Gracias por tu paciencia y por aguantar mis chistes malos.", "🙏"),
    ("Cupón de tarea", "Hoy lavo yo los platos. Solo hoy. No te acostumbres. 🍽️", "🍽️"),
    (
        "Foto del año",
        "Mira esta foto. ¿Ves lo hermosa que eres? Yo siempre lo veo.",
        "🖼️",
    ),
    (
        "Cupón de paseo",
        "Caminata y chocolate caliente, hablando de todo y de nada. ☕",
        "☕",
    ),
    (
        "Casi Navidad",
        "Mi corazón ya está envuelto en papel de regalo... para ti. 🎀",
        "🎀",
    ),
    (
        "Nochebuena",
        "Mañana es Navidad, pero contigo todos los días son especiales.",
        "🌟",
    ),
    (
        "¡FELIZ NAVIDAD!",
        "Mi regalo final eres tú. Te amo con todo mi corazón. ❤️🎄",
        "🎅",
    ),
]


def guardar(d):
    with open(DATOS, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def cargar():
    if not os.path.exists(DATOS):
        guardar(
            {
                "nombre": "mi princesa",
                "regalos": [
                    {"titulo": t, "texto": x, "emoji": e, "imagen": ""}
                    for t, x, e in DEFECTO
                ],
            }
        )
    with open(DATOS, encoding="utf-8") as f:
        return json.load(f)


def protegido(f):
    @wraps(f)
    def w(*a, **k):
        au = request.authorization
        if not au or au.password != CLAVE:
            return Response(
                "Se necesita la clave", 401, {"WWW-Authenticate": 'Basic realm="Panel"'}
            )
        return f(*a, **k)

    return w


@app.route("/")
def calendario():
    return render_template(
        "calendario.html", datos=cargar(), base="/static/", prueba=True
    )


@app.route("/admin", methods=["GET", "POST"])
@protegido
def admin():
    d = cargar()
    if request.method == "POST":
        d["nombre"] = request.form.get("nombre", "").strip() or "mi princesa"
        for i, r in enumerate(d["regalos"], 1):
            r["titulo"] = request.form.get(f"titulo{i}", "").strip()
            r["texto"] = request.form.get(f"texto{i}", "").strip()
            r["emoji"] = request.form.get(f"emoji{i}", "").strip() or "🎁"
            f = request.files.get(f"foto{i}")
            if request.form.get(f"borrar{i}") or (f and f.filename):
                if r["imagen"]:
                    try:
                        os.remove(os.path.join(FOTOS, r["imagen"]))
                    except OSError:
                        pass
                r["imagen"] = ""
            if f and f.filename:
                ext = os.path.splitext(f.filename)[1].lower()
                if ext in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
                    r["imagen"] = f"dia{i}_{uuid.uuid4().hex[:6]}{ext}"
                    f.save(os.path.join(FOTOS, r["imagen"]))
        m = request.files.get("musica")
        if m and m.filename:
            m.save(MUSICA)
        guardar(d)
        return redirect("/admin?ok=1")
    return render_template("admin.html", datos=d, musica=os.path.exists(MUSICA))


@app.route("/exportar")
@protegido
def exportar():
    d = cargar()
    mem = io.BytesIO()
    with zipfile.ZipFile(mem, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "index.html",
            render_template("calendario.html", datos=d, base="", prueba=False),
        )
        for r in d["regalos"]:
            p = os.path.join(FOTOS, r["imagen"]) if r["imagen"] else ""
            if p and os.path.exists(p):
                z.write(p, "fotos/" + r["imagen"])
        if os.path.exists(MUSICA):
            z.write(MUSICA, "musica.mp3")
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name="calendario_adviento.zip")


if __name__ == "__main__":
    cargar()
    print(
        "\n  Calendario:  http://localhost:5000\n  Panel:       http://localhost:5000/admin  (clave: %s)\n"
        % CLAVE
    )
    app.run(host="0.0.0.0", port=5000, debug=False)
