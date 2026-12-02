"""Publicación automática; se ejecuta en GitHub, sin iniciar un servidor."""
import hashlib
import json
import shutil
from pathlib import Path


def construir():
    from flask import render_template
    from app import app, cargar

    raiz = Path(__file__).resolve().parent
    datos = cargar()
    if not isinstance(datos.get('nombre'), str):
        raise ValueError('El nombre debe ser un texto.')
    regalos = datos.get('regalos')
    if not isinstance(regalos, list) or len(regalos) != 24:
        raise ValueError('Se requieren exactamente 24 regalos en datos.json.')
    fotos = raiz / 'static' / 'fotos'
    for dia, regalo in enumerate(regalos, 1):
        for campo in ('titulo', 'texto', 'emoji', 'imagen'):
            if not isinstance(regalo.get(campo), str):
                raise ValueError(f'Día {dia}: {campo} debe ser texto.')
        nombre = regalo['imagen']
        if nombre:
            if '/' in nombre or '\\' in nombre or Path(nombre).name != nombre:
                raise ValueError(f'Día {dia}: imagen debe ser solo el nombre del archivo.')
            if not (fotos / nombre).is_file():
                raise ValueError(f'Día {dia}: falta static/fotos/{nombre}. Súbela con Git.')

    salida = raiz / '_site'
    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir()
    static = raiz / 'static'
    if static.is_dir():
        shutil.copytree(static, salida / 'static')
    # Cambia la URL de medios en cada versión, incluso si conservan su nombre.
    digest = hashlib.sha256()
    digest.update(json.dumps(datos, ensure_ascii=True, sort_keys=True).encode())
    plantilla = raiz / 'templates' / 'calendario.html'
    digest.update(plantilla.read_bytes())
    for archivo in sorted(static.rglob('*')) if static.exists() else []:
        if archivo.is_file():
            digest.update(str(archivo.relative_to(static)).encode())
            digest.update(archivo.read_bytes())
    version = digest.hexdigest()[:16]
    with app.app_context():
        html = render_template('calendario.html', datos=datos,
                               base='static/', prueba=False)
    foto_expr = "BASE + 'fotos/' + r.imagen"
    musica_expr = "BASE + 'musica.mp3'"
    html = html.replace(foto_expr, foto_expr + " + '?v=" + version + "'")
    html = html.replace(musica_expr, musica_expr + " + '?v=" + version + "'")
    (salida / 'index.html').write_text(html, encoding='utf-8')
    (salida / '.nojekyll').touch()
    print(f'Publicación preparada: 24 regalos; versión {version}.')


if __name__ == '__main__':
    construir()
