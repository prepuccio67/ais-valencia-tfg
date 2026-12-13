# Sistema AIS – Puerto de València (TFG)

Captura 24/7 de posiciones AIS de buques para estudiar los tiempos de espera en
las terminales de contenedores del Puerto de València.

- **Collector:** programa sin pantalla que escucha varias fuentes AIS (aisstream.io
  hasta su cierre el 31/12/2026, Open Waters AIS desde el 12/2026 y OpenSeaFeed, caído
  desde el 03/12/2026), guarda una muestra de posiciones en SQLite y ofrece una API.
- **Viewer:** visor web con mapa que sirve el propio Collector (ver «El visor»).

Documentación: [DISEÑO.md](DISEÑO.md) · [ROADMAP.md](ROADMAP.md) ·
[DECISIONES.md](DECISIONES.md) · [LIMITACIONES.md](LIMITACIONES.md).
La versión anterior (GitHub Actions + CSV, del 27/10 al 01/11/2026) está
retirada y guardada en `legacy/`, con sus datos (`legacy/datos/`). Su cuadro de
mando sigue publicado en GitHub Pages (`docs/`), congelado en su último estado.

---

## Arrancar en tu PC (Windows)

Todo se pega en **PowerShell**, dentro de la carpeta del proyecto:

```powershell
cd C:\Users\marco\Desktop\TFG\captura_AIS
```

### 1. Solo la primera vez (en el PC de Marcos ya está hecho)

Requiere Python 3.12 (`winget install Python.Python.3.12 --scope user`).

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Abre `.env` con el Bloc de notas y rellénalo:
- `DATA_DIR`: carpeta de datos, por ejemplo `C:/Users/marco/Desktop/TFG/ais_datos`.
- `API_TOKEN`: un token largo. Para generarlo:
  `.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"`
- `AISSTREAM_API_KEY`: tu clave de aisstream.io.

### 2. Arrancar y parar

| Qué | Comando |
|---|---|
| Arrancar (hasta que lo pares) | `.venv\Scripts\python.exe -m collector.main` |
| Prueba de N minutos | `.venv\Scripts\python.exe -m collector.main --minutes 30` |
| Parar | `Ctrl + C` (guarda lo pendiente antes de salir) |
| Tests automáticos | `.venv\Scripts\python.exe -m unittest discover -s tests -t .` |

### 3. Comprobar que funciona

Con el Collector en marcha, abre en el navegador (sustituye `TU_TOKEN` por el de tu `.env`):

- `http://127.0.0.1:5080/api/health?token=TU_TOKEN` → `"status": "ok"`
- `http://127.0.0.1:5080/api/zone?zone=VALENCIA&token=TU_TOKEN` → estadísticas de la zona
- `http://127.0.0.1:5080/api/gaps?zone=VALENCIA&token=TU_TOKEN` → huecos registrados

## Dónde quedan los datos

```
DATA_DIR/
├── Zones/VALENCIA/zone.json          definición de la zona
├── Zones/VALENCIA/current.db         base de datos SQLite del periodo actual (se abre con "DB Browser for SQLite")
├── Zones/VALENCIA/archive/           segmentos cerrados: VALENCIA_2026.db, más tarde VALENCIA_2026.db.zst
├── Zones/VALENCIA/archive-catalog.json  catálogo: qué segmento cubre qué fechas
└── logs/collector.log                registro (conexiones, caídas, huecos)
```

En la base, las vistas `v_position`, `v_gap` y `v_event` muestran las horas
como texto legible (UTC).

## El visor

En **PowerShell**, dentro de la carpeta del proyecto:

```powershell
cd C:\Users\marco\Desktop\TFG\captura_AIS
.\deploy\abrir_visor.ps1
```

El script abre un túnel SSH al servidor (una ventana negra que hay que dejar
abierta) y el navegador en `http://127.0.0.1:5081/`. Qué se puede hacer:

- **Mapa** (OpenStreetMap) con cada buque como un triángulo orientado según su
  proa o rumbo, de color según la velocidad. Los de carga de 100 m o más se ven
  más grandes. Cada buque sigue en el mapa hasta 60 min después de su última
  posición; a partir de 30 min se ve atenuado y la etiqueta dice «hace X min».
- **Lista lateral** con buscador por nombre o MMSI y filtro «solo carga ≥ 100 m».
- **Ficha del buque** al pulsarlo: IMO, tipo, eslora, destino, calado, ETA,
  estado AIS…
- **Ruta de 24 h, 3 días o 7 días**, con un botón **Reproducir** a x60, x600 o
  x3600.
- **Línea temporal:** la barra de abajo permite ver el puerto en cualquier
  momento desde que empezó la captura. La franja azul son los mensajes
  recibidos por hora y la roja, los **huecos**. El botón «● En directo» vuelve
  al momento actual (se actualiza cada 30 s).
- **Aviso de huecos** arriba a la derecha (púlsalo para ver la lista), estado
  de cada fuente y contadores.

### Escalas y tiempos de espera (botón «📊 Escalas», Fase 7)

Cuadro de mando en `http://127.0.0.1:5081/escalas`, con el mismo túnel y el
mismo token que el visor. Se recalcula solo cada 10 min. Muestra:

- **Cifras clave:**
  - buques esperando fuera y atracados ahora mismo;
  - escalas completas;
  - espera y estancia medianas en las terminales de contenedores.
- **Cola en el fondeadero:** buques esperando fuera, hora a hora.
- **Espera por terminal** (MSC, CSP, APM y otros muelles): mediana y
  percentil 90, con una tabla con las cifras.
- **Reparto de las esperas** y **atraques por día** y terminal.
- **Mapa de comprobación:** recintos de las terminales, fondeadero y punto de
  atraque de cada escala.
- **Tabla de escalas**, filtrable por calidad, y botón **⬇ CSV**. El archivo se
  abre directamente en Excel: separador `;`, coma decimal y horas en UTC.

**Método** (D-15):
- **Atracado** = dentro del recinto portuario y a 0,5 kn o menos.
- **Esperando** = fuera del recinto y a 1 kn o menos.
- **Espera** = tiempo fondeado (o a la deriva) hasta que el buque arranca hacia
  el puerto. **Estancia** = del atraque al desatraque.
- **Buques incluidos:** solo los de carga (tipos AIS 70–79) de 100 m o más.
- **Estadísticas:** usan solo las escalas **OK** (vistas de principio a fin).
  - DUDOSA: llegada o salida no vistas, hueco de datos o estancia muy corta.
  - EXCLUIDA: se fue sin atracar.
  - EN CURSO: todavía no ha terminado.

Las subzonas están en `Zones/VALENCIA/subzones.geojson` (en el servidor,
`/srv/ais/Zones/VALENCIA/`). Se pueden corregir con https://geojson.io, y el
cálculo se rehace solo con los recintos nuevos. Desde la línea de órdenes:
`sudo -u ais /opt/ais/venv/bin/python -m collector.analysis --csv /tmp/escalas.csv`.

### Zonas (botón «✎ Zonas»)

- **Crear** una zona nueva: identificador (no se puede cambiar después),
  nombre, fuentes AIS y geometría, que se puede definir de cuatro maneras:
  1. **Rectángulo:** norte, sur, este y oeste en grados decimales.
  2. **Lista de puntos:** una línea por vértice, «latitud, longitud», como en
     Google Maps.
  3. **GeoJSON:** pegarlo o elegir un archivo `.geojson` (Polygon, Feature o
     FeatureCollection).
  4. **Dibujar con el ratón:** rectángulo con dos clics o polígono clic a clic
     (doble clic para cerrar). Después se pueden **arrastrar los vértices**; con
     clic derecho se borra uno.
- **Editar** una zona: nombre, descripción, fuentes o geometría. Lo ya
  capturado no cambia, y el cambio de geometría queda registrado (con la
  versión anterior y la nueva).
- **Desactivar o activar:** una zona desactivada deja de capturar pero
  **conserva todo su histórico**, que se puede seguir consultando. El periodo
  inactivo queda registrado como hueco `zone_disabled`.
- Al guardar, el Collector **se recarga solo** en 1–2 s para aplicar el cambio.
  La pausa queda registrada.
- Límites de seguridad: rectángulo envolvente de 25 grados² como máximo
  (València mide 0,13), 200 vértices y ningún polígono que se cruce consigo
  mismo.

Todas las horas están en **UTC**. La página no lleva datos: los pide a la API
con el token, que se guarda solo mientras la pestaña está abierta.

## En el servidor (Oracle Cloud, Collector `VALENCIA-01`)

Máquina Ubuntu 24.04 (Ampere A1, Madrid) capturando 24/7 desde el 29/10/2026.
El PC de Marcos tiene el alias SSH `ais-oracle` (en `%USERPROFILE%\.ssh\config`).

| Qué | Comando (PowerShell del PC) |
|---|---|
| ¿Está funcionando? | `ssh ais-oracle "systemctl is-active ais-collector"` → `active` |
| Ver el registro en directo | `ssh ais-oracle "sudo journalctl -u ais-collector -f"` (Ctrl+C para salir) |
| Abrir la API en el navegador | `.\deploy\abrir_visor.ps1` |
| Descargar las copias al PC | `.\deploy\descargar_copias.ps1` |
| Reiniciar el Collector | `ssh ais-oracle "sudo systemctl restart ais-collector"` |
| Parar el Collector | `ssh ais-oracle "sudo systemctl stop ais-collector"` (queda registrado como hueco `maintenance`) |
| Actualizar el código | `ssh ais-oracle "cd /opt/ais && sudo git pull && sudo systemctl restart ais-collector"` |

### Archivo de segmentos (Fase 6)

Cada zona guarda un archivo por periodo (por defecto, un año):
- **El 1 de enero a las 00:00 UTC**, el Collector se recarga solo (pausa de 1–2 s,
  registrada) y `current.db` pasa a `archive/VALENCIA_2026.db`. Antes de darlo por
  bueno, lo comprueba, calcula su huella SHA-256 y lo anota en el catálogo. Después
  sigue en un `current.db` nuevo, que conserva las fichas de los buques.
- **Al año de cerrarse**, el segmento se comprime (`.db.zst`, unas 3 veces más
  pequeño).
- **Las consultas y el visor** leen todos los segmentos sin que se note. Un segmento
  comprimido se descomprime solo, en `archive/cache/`.
- **La copia de seguridad** sube cada segmento cerrado una vez, a la carpeta
  `archive/` del bucket.

| Qué (en el servidor) | Comando |
|---|---|
| Ver los segmentos | `sudo -u ais /opt/ais/venv/bin/python -m collector.archive_tools estado` |
| Verificar y comprimir lo que toca (lo hace `ais-archive.timer` a las 04:30 UTC) | `sudo systemctl start ais-archive` |
| Comprimir ya un segmento | `sudo -u ais /opt/ais/venv/bin/python -m collector.archive_tools comprimir VALENCIA_2026` |
| Mover un segmento a otro disco | `sudo -u ais /opt/ais/venv/bin/python -m collector.archive_tools mover VALENCIA_2026 /mnt/disco2/ais` |
| Catálogo por la API | `/api/catalog?zone=VALENCIA` |

Comprimir y mover siguen siempre el mismo orden:
1. copiar;
2. comprobar que la copia es idéntica a la de origen;
3. anotar el cambio en el catálogo;
4. **solo entonces** borrar el original.

Si un disco con segmentos no está montado, las consultas devuelven lo demás y
avisan de qué fechas faltan (`segments_unavailable`).

Cómo está montado (DISEÑO.md §7):
- **Código** en `/opt/ais`; **datos** en `/srv/ais`, un disco aparte de 100 GB
  que se monta solo al arrancar. Si ese disco no está, el Collector no arranca,
  para no escribir en el disco equivocado.
- **Servicio `ais-collector`:** arranca con la máquina y se relanza a los 10 s
  si se cae.
- **Copia de seguridad:** `ais-backup.timer` la lanza a las 03:30 UTC. La copia
  se verifica antes de darla por buena y se sube a Object Storage.
- **Mantenimiento del archivo:** `ais-archive.timer`, a las 04:30 UTC.
  Comprueba la huella de cada segmento cerrado y comprime los que ya toca.
- **Cortafuegos:** solo está abierto el puerto 22 (SSH, solo con llave). La
  API escucha únicamente dentro de la máquina.
- **Pruebas superadas el 29/10/2026:** reinicio completo de la máquina
  (recuperación en unos 30 s, con su hueco registrado) y corte de red de
  aisstream (detectado, registrado y reconectado solo, sin hueco de zona porque
  OpenSeaFeed siguió recibiendo).
