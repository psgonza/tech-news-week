# Tech News Week

Blog bilingüe con Hugo y el tema [Terminal](https://themes.gohugo.io/themes/hugo-theme-terminal/) de panr. Inglés en `/` y español en `/es/`. La copia del tema corresponde a `8ef994c0e0303861b1204d1248541af06c9bfea6` y conserva su licencia MIT.

## Probar la edición

Con Python 3.10 o superior y Hugo en el PATH:

```sh
python3 edicion.py preview 2026-12-06 --base-url http://127.0.0.1:8765/
python3 -m http.server 8765 --bind 127.0.0.1 --directory build/preview
```

La vista editorial contiene una lista de titulares y fuentes. Está marcada como borrador y se crea fuera del directorio de contenido del blog.

Para preparar la salida se pasan los números elegidos, en el orden de publicación. Puede seleccionarse cualquier cantidad de candidatas. Esta orden compila HTML y RSS bilingües:

```sh
python3 edicion.py edicion 2026-12-06 3 8
```

Añade `--guardar` al aprobar una edición para incorporar su Markdown bilingüe al archivo. Hugo muestra tres semanas por página en cada idioma. En un despliegue futuro se publicará únicamente `build/edicion`, compilado con `--base-url` apuntando al dominio elegido. El ciclo semanal y el despliegue al VPS están pendientes.

## Historial en Git

`editorial/` conserva las candidatas y sus fuentes. `content/editions/` conserva las ediciones aprobadas en inglés y español. Guarda ambas traducciones en el mismo commit al cerrar una semana. El tema, la configuración y los scripts también se versionan para que Hugo pueda reconstruir el sitio.

El HTML compilado se genera en `build/` para la vista previa o el despliegue. Ese directorio está ignorado por Git.
