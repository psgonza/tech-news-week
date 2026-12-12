# Tech News Week

Blog bilingüe con Hugo y el tema [Terminal](https://themes.gohugo.io/themes/hugo-theme-terminal/) de panr. Inglés en `/` y español en `/es/`. La copia del tema corresponde a `8ef994c0e0303861b1204d1248541af06c9bfea6` y conserva su licencia MIT.

## Criterios editoriales

La selección semanal cubre cloud, IA, Bitcoin, blockchain, software abierto y seguridad. Prepara una lista numerada de las novedades más relevantes de los últimos siete días. La edición incluye los titulares elegidos y explica en ambos idiomas qué pasó y por qué importa.

En seguridad, prioriza CVE con explotación confirmada, fallos de gran impacto en software muy usado e incidentes relevantes en cloud, infraestructura o cadena de suministro. Una actualización importante de una noticia anterior también puede entrar si cambia el alcance, la evidencia de explotación o el parche disponible.

Contrasta la explotación con el [catálogo KEV de CISA](https://github.com/cisagov/kev-data). Comprueba productos, versiones afectadas y mitigaciones en el aviso original del fabricante o mantenedor. Usa [GitHub Advisory Database](https://github.com/advisories) y [Debian Security](https://www.debian.org/security/) como fuentes adicionales. Para cada CVE, incluye su identificador, quién está afectado, el estado de explotación según las fuentes y dónde consultar el parche o la mitigación.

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

Añade `--guardar` al aprobar una edición para incorporar su Markdown bilingüe al archivo. Hugo muestra las noticias completas de tres semanas por página en cada portada. El archivo de ediciones y sus feeds RSS siguen disponibles por idioma.

## Historial en Git

`editorial/` conserva las candidatas y sus fuentes. `content/editions/` conserva las ediciones aprobadas en inglés y español. Guarda ambas traducciones en el mismo commit al cerrar una semana. El tema, la configuración y los scripts también se versionan para que Hugo pueda reconstruir el sitio.

El HTML compilado se genera en `build/` para la vista previa o el despliegue. Ese directorio está ignorado por Git.

## Publicar en el VPS

Después de guardar y versionar la edición, ejecuta `python3 publicar.py`. El comando compila el commit actual con Hugo, transfiere el sitio estático al VPS con la clave SSH del Mac y comprueba las portadas HTTPS en ambos idiomas. Si falla la comprobación, recupera la versión anterior.

El VPS autoriza a `pablo` a ejecutar sin contraseña únicamente `/usr/local/sbin/tech-news-week-publish`, instalado como `root` a partir de `ops/publicar-vps.py`. El comando acepta un ZIP de archivos estáticos por la entrada estándar y actualiza la versión servida por Caddy. La instalación o modificación del publicador requiere acceso administrativo.
