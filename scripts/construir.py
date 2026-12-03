#!/usr/bin/env python3
"""Genera index.html y eventos.html a partir de data/*.json y plantillas/*.j2.

Lo ejecuta GitHub Actions cada vez que alguien guarda cambios en el editor
(Pages CMS). También reduce el tamaño de las fotos nuevas que sean muy grandes.
Uso local:  python3 scripts/construir.py
"""
import json, os, re, sys
from urllib.parse import quote
from markupsafe import Markup, escape
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from PIL import Image, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_LADO = 1600          # px: lado más largo de una foto publicada
MAX_PESO = 450 * 1024    # bytes: si pesa más, se vuelve a comprimir

ICONOS = {
 "comercio": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linejoin=\"round\"><path d=\"M4 9h16l-1.5 10h-13Z\"/><path d=\"M8.5 9V7a3.5 3.5 0 0 1 7 0v2\"/></g></svg>",
 "campo": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 20v-8\"/><path d=\"M12 12c0-4 2.7-6.6 7-7-.2 4.3-3 7-7 7Z\"/><path d=\"M12 15c0-3-2.1-5.2-5.5-5.5.2 3.4 2.3 5.5 5.5 5.5Z\"/><path d=\"M5 20h14\"/></g></svg>",
 "vivienda": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linejoin=\"round\"><path d=\"M4 11 12 4l8 7\"/><path d=\"M6 10v10h12V10\"/><path d=\"M10 20v-5h4v5\"/></g></svg>",
 "consumo": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linejoin=\"round\"><rect x=\"3\" y=\"6\" width=\"18\" height=\"12\" rx=\"2\"/><circle cx=\"12\" cy=\"12\" r=\"2.5\"/></g></svg>",
 "industria": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linejoin=\"round\"><path d=\"M3 20V10l5 3V10l5 3V10l5 3v7Z\"/><path d=\"M18 13V5h2v15\"/></g></svg>",
 "servicio": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><g fill=\"none\" stroke=\"#2f6a1c\" stroke-width=\"1.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M14.5 6.5a4 4 0 0 0-5 5L4 17l3 3 5.5-5.5a4 4 0 0 0 5-5l-2.5 2.5-2.5-.5-.5-2.5Z\"/></g></svg>"
}

def leer(nombre):
    with open(os.path.join(RAIZ, 'data', nombre), encoding='utf-8') as f:
        return json.load(f)

def solo_digitos(t):
    return re.sub(r'\D', '', str(t or ''))

def optimizar(ruta):
    """Reduce fotos subidas desde el teléfono (tamaño y peso). Devuelve (ancho, alto)."""
    im = Image.open(ruta)
    ancho, alto = im.size
    ext = os.path.splitext(ruta)[1].lower()
    grande = max(ancho, alto) > MAX_LADO or os.path.getsize(ruta) > MAX_PESO
    if ext in ('.jpg', '.jpeg', '.png', '.webp') and grande:
        im = ImageOps.exif_transpose(im)
        im.thumbnail((MAX_LADO, MAX_LADO), Image.LANCZOS)
        if ext in ('.jpg', '.jpeg'):
            im.convert('RGB').save(ruta, quality=82, optimize=True, progressive=True)
        elif ext == '.png':
            im.save(ruta, optimize=True)
        else:
            im.save(ruta, quality=82)
        print('  foto optimizada:', os.path.relpath(ruta, RAIZ), im.size)
        ancho, alto = im.size
    return ancho, alto

_fotos = {}
def foto(valor):
    """'/img/x.jpg' -> {src:'img/x.jpg', w, h, clase}"""
    rel = str(valor or '').strip().lstrip('/')
    if not rel:
        raise SystemExit('Falta una foto en los datos.')
    if rel not in _fotos:
        ruta = os.path.join(RAIZ, rel)
        if not os.path.exists(ruta):
            raise SystemExit('No se encontró la foto: ' + rel)
        w, h = optimizar(ruta)
        clase = ' is-tall' if h > w else (' is-square' if h == w else '')
        _fotos[rel] = {'src': quote(rel), 'w': w, 'h': h, 'clase': clase}
    return _fotos[rel]

def resaltar(t):
    """Texto entre *asteriscos* se muestra resaltado en verde."""
    partes = str(escape(t or '')).split('*')
    out = ''.join(('<em>%s</em>' % p) if i % 2 else p for i, p in enumerate(partes))
    return Markup(out)

def numero(n):
    n = float(n)
    return str(int(n)) if n.is_integer() else ('%g' % n)

def unir(lista, conj):
    l = [numero(x) for x in lista]
    return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' ' + conj + ' ' + l[-1]

def main():
    contacto = leer('contacto.json')
    tasas = leer('tasas.json')
    wa = 'https://wa.me/503' + solo_digitos(contacto['whatsapp'])
    def wa_msg(sobre):
        return wa + '?text=' + quote('Hola, Mi Crédito. Quiero información sobre ' + sobre + '.', safe='')
    def wa_credito(tema):
        t = str(tema or '').strip().rstrip('.')
        t = re.sub(r'^(el )?cr[ée]dito( para| de)? ', '', t, flags=re.I)
        return wa_msg('el crédito de ' + t.lower())
    datos = dict(
        contacto=contacto, tasas=tasas,
        carrusel=leer('carrusel.json'), creditos=leer('creditos.json'),
        clientes=leer('clientes.json'), nosotros=leer('nosotros.json'),
        wa=wa, tel='tel:+503' + solo_digitos(contacto['telefono']),
        wa_msg=wa_msg, wa_credito=wa_credito, foto=foto,
        icono=lambda k: Markup(ICONOS.get(k, ICONOS['comercio'])),
        tasa=numero(tasas['plazo_fijo_tasa']),
        plazos_o=unir(tasas['plazo_fijo_plazos'], 'o'),
        plazos_y=unir(tasas['plazo_fijo_plazos'], 'y'),
        accion_corta=re.sub(r'\.00$', '', tasas['accion_preferente']),
    )
    env = Environment(loader=FileSystemLoader(os.path.join(RAIZ, 'plantillas')),
                      autoescape=True, undefined=StrictUndefined, keep_trailing_newline=True,
                      trim_blocks=True)
    env.filters['resaltar'] = resaltar
    paginas = [('index.html', dict(inicio='#inicio', raiz='', ancla='')),
               ('eventos.html', dict(inicio='/', raiz='/', ancla='/'))]
    for nombre, extra in paginas:
        html = env.get_template(nombre + '.j2').render(**datos, **extra)
        with open(os.path.join(RAIZ, nombre), 'w', encoding='utf-8') as f:
            f.write(html)
        print('generado:', nombre)
    # fotos de eventos
    try:
        for ev in leer('eventos.json'):
            for v in [ev.get('foto')] + list(ev.get('galeria') or []):
                if v:
                    r = os.path.join(RAIZ, str(v).lstrip('/'))
                    if os.path.exists(r):
                        optimizar(r)
    except Exception as e:
        print('aviso (eventos):', e)

if __name__ == '__main__':
    main()
