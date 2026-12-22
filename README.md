# Laxmi & Company website

A static site with no build step: upload `index.html`, `css`, `js` and `assets` to any web host.

- `index.html`: page structure, addresses and phone numbers
- `js/i18n.js`: every word, in English, Hindi and Gujarati
- `js/main.js`: languages, products, enquiry form, films. `PHONE` at the top is the WhatsApp number that receives enquiries
- `assets/packs`: pack photos. `assets/films`: one film and one still per step, `-p` for phones and `-l` for wide screens

**Work in progress:** the stills in `assets/films` are low-resolution previews. The `.mp4` films, the Kesariveer pack pictures and the turning bottles are still to be added.

## Films (`render/`)

Made with Blender's Python module (`pip install bpy pillow`). Scanned surfaces and lighting come from Poly Haven (CC0): run `get_assets.py` inside `render/ph`, for example `python3 ../get_assets.py t:concrete_floor_02:2k h:bloem_field_sunrise:2k m:cement_bag:1k`.

- `kit.py`: bottles, jars, tins, oil, flowers, light and camera. `scenes.py`: marble, field and kitchen scenes. `factory.py`: the mill (cleaning, pressing, filtering, bottling)
- `bash queue.sh` renders everything, phones first; `encode.sh "0_p 3_p"` turns frames into web films
