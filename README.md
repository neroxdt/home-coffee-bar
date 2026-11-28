# Home Coffee Bar · Ninja Luxe Café ES601

Guía personal para preparar 32 bebidas en la Ninja ES601, pensada para abrirse desde el celular
escaneando un QR pegado junto a la cafetera.

- **URL (fija, la que codifica el QR):** https://neroxdt.github.io/home-coffee-bar/
- **Hosting:** GitHub Pages, rama `main`, carpeta raíz. Cada push a `main` publica en 1–2 minutos.
- **Todo está en un solo archivo:** `index.html` (HTML + CSS + JS). Las fotos están en `images/<id>.jpg`.

## Ver en local

```bash
python3 -m http.server 8080   # desde esta carpeta → http://localhost:8080
```

(También funciona abriendo `index.html` directamente.)

## Cambiar o agregar una receta

1. En `index.html`, busca `const R = [` y edita o copia un objeto de receta (`id`, `name`, `ing`,
   `buttons`, `steps`…). Los pasos comunes (moler, compactar, espumar) salen de los bloques de `S`.
2. Foto: guarda `images/<id>.jpg` en 480×480 y agrega su crédito en `CREDITS`.
3. Haz commit y push a `main`. **El QR no cambia**: sigue apuntando a la misma URL.

## QR y etiqueta

`qr/` tiene el QR (`qr.png`, `qr.svg`) y la etiqueta de 7 × 9 cm (`label.pdf`, `label.png` a 300 dpi,
`label.svg`). Para regenerarla:

```bash
pip install "qrcode[pil]" opencv-python-headless
python scripts/generate_qr.py https://neroxdt.github.io/home-coffee-bar/
```

El script verifica que el QR decodifique exactamente la URL.

## Fuentes

Controles según el panel de la ES601 y los manuales oficiales Ninja (detalle y créditos de las fotos en
la página "Fuentes" del sitio).
