# Mi Crédito S.C. — sitio web

Sitio oficial de **MI CRÉDITO S.C. DE R.L. DE C.V.**, Ciudad El Triunfo, Usulután Norte, El Salvador.

- Dominio: https://micreditosc.com
- Página única en HTML/CSS/JS, sin dependencias. Publicado con GitHub Pages desde la rama `main`.
- Fotografías: todas son de clientes reales de Mi Crédito, usadas con su autorización.

## Editar el contenido

El contenido editable vive en `data/*.json` y se cambia desde Pages CMS
(micreditosc.com/admin). No edites `index.html` ni `eventos.html` a mano:
se generan con `python3 scripts/construir.py` a partir de `plantillas/`.
GitHub Actions (`.github/workflows/construir.yml`) los regenera y publica
cada vez que se guarda un cambio en `data/`, `plantillas/`, `scripts/` o `img/`.
