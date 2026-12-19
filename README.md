# Menu

Menú semanal de la casa (Rodri y Dianna), construido desde `menus/*.md` y publicado en GitHub Pages:

https://roalfonsin.github.io/menu/

## Agregar un menú nuevo

1. Copia el `.md` de la semana en `menus/` con nombre `menu-AAAA-MM-DD_AA.md` (la fecha de inicio manda el orden).
2. `python3 build_site.py` para probar en local (`docs/index.html`).
3. Commit y push a `main`: el workflow reconstruye `docs/` y publica. El menú más reciente queda como portada y los anteriores aparecen enlazados al final.

## Formato del markdown

- `# Título` — encabezado de la página; el primer párrafo es la nota de estrategia.
- `## Lunes 7` (+ `— etiqueta` opcional) — un día; debajo, `- **Desayuno:** ...`, `- **Comida:** ...`, `- **Cena:** ...`.
- `---` y `# Lista del súper` — separan el menú de la lista; cada `##` siguiente es un grupo con viñetas.
