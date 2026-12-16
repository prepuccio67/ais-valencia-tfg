# Registro de decisiones

Cada entrada recoge: fecha, decisión, alternativas consideradas y motivo. Las
fuentes de la Fase 0 se consultaron el 28/10/2026.

---

## D-01 · 27/10/2026 · Abandonar GitHub Actions como capturador principal
- **Decisión:** migrar la captura a un servidor encendido 24/7.
- **Alternativas:** seguir con GitHub Actions cada 30 min; usar el PC personal.
- **Motivo:** el primer día GitHub ejecutó muy pocas de las tareas programadas.
  Hubo unos 70 min de datos en 21 h, con huecos de hasta 7 h. El PC no está
  siempre encendido. GitHub Actions sigue funcionando hasta que el servidor
  capture, porque algunos datos son mejor que ninguno.

## D-02 · 28/10/2026 · Fuente doble: OpenSeaFeed + aisstream.io a la vez
- **Decisión:** capturar de las dos fuentes al mismo tiempo, guardando de qué
  fuente procede cada posición.
- **Alternativas:** solo OpenSeaFeed (la del tutor); solo aisstream; una
  principal y otra de reserva.
- **Motivo:**
  - Las dos son gratuitas y usan el mismo formato de mensajes, así que el coste
    extra es mínimo.
  - OpenSeaFeed se declara «early development», no tiene garantía de servicio y
    no sabemos qué receptor cubre València.
  - aisstream tampoco ofrece garantía de servicio.
  - Con las dos a la vez, la caída de una no deja hueco, y se puede comparar su
    cobertura para la memoria.
- **Fuentes:** [openseafeed.com](https://www.openseafeed.com/),
  [API OpenSeaFeed](https://openseafeed.com/docs.html),
  [README OpenSeaFeed](https://github.com/BetterInc/openseafeed) (datos CC BY 4.0),
  [documentación aisstream](https://aisstream.io/documentation).

## D-03 · 28/10/2026 · Oracle Cloud con cuenta de pago por uso
- **Decisión:** usar Oracle Cloud y pasar la cuenta a pago por uso (Pay As You
  Go), con alerta de presupuesto y cuotas. Decidido por Marcos.
- **Alternativas:** cuenta solo Always Free (gratuita); otro proveedor de pago
  (unos 4–5 €/mes); una Raspberry Pi en casa.
- **Motivo:**
  - Oracle puede recuperar las máquinas Always Free «inactivas»: menos del 20 %
    de CPU (percentil 95) y de red durante 7 días, y en A1 también de memoria.
    Un capturador AIS cumple ese perfil.
  - Oracle comunicó que la recuperación afecta a clientes «Always Free only»;
    lo hemos visto citado en su foro, no en la documentación [VERIFICAR].
  - Lo Always Free sigue siendo gratis tras pasar a pago por uso.
  - Los presupuestos solo avisan (se revisan cada 24 h) y no bloquean el gasto,
    de ahí las cuotas.
- **Fuentes:** [Always Free Resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm),
  [Budgets](https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/budgetsoverview.htm),
  [FAQ Free Tier](https://www.oracle.com/cloud/free/faq/),
  [foro Oracle](https://community.oracle.com/customerconnect/discussion/672339).

## D-04 · 28/10/2026 · Python + aiohttp + SQLite + Leaflet (propuesta)
- **Decisión:** el Collector y la API en Python 3.12 con `aiohttp`, una SQLite
  por zona y un visor web con Leaflet.
- **Alternativas:** C#/.NET como el tutor; FastAPI; PostgreSQL/PostGIS.
- **Motivo:**
  - Ya hay código en Python y el servidor es Linux.
  - `aiohttp` cubre a la vez el cliente WebSocket con compresión y el servidor
    HTTP, con una sola dependencia.
  - SQLite reproduce el diseño del tutor (un archivo por zona y periodo) sin
    servidor de base de datos, que en 1 GB de RAM sería una carga.

## D-05 · 28/10/2026 · Muestreo en lugar de guardar todos los mensajes (propuesta)
- **Decisión:**
  - 1 posición por minuto si el buque se mueve y 1 cada 10 min si está parado;
  - siempre al cambiar el estado de navegación o al pasar de parado a en marcha
    (o al revés).
- **Alternativas:** guardar todo (unas 10 veces más volumen); intervalo fijo
  para todos.
- **Motivo:** los tiempos de espera se miden en horas, así que con precisión de
  minutos basta. Las reglas por evento conservan las horas exactas de atraque y
  salida. Volumen estimado: unos 6 MB/día.

## D-06 · 28/10/2026 · Acceso al visor por túnel SSH (propuesta)
- **Decisión:** la API solo escucha dentro del servidor y se accede mediante un
  túnel SSH. Además, el token es obligatorio.
- **Alternativas:** HTTPS público con token.
- **Motivo:** solo hay que abrir un puerto (22). No hace falta dominio ni
  certificado. La API no queda expuesta a Internet.

## D-07 · 28/10/2026 · Datos en un disco separado del sistema (propuesta)
- **Decisión:** un block volume de 100 GB montado en `/srv/ais`.
- **Alternativas:** todo en el disco de arranque.
- **Motivo:** si hubiera que recrear la máquina, los datos se conectan a la
  nueva sin copiarlos. Además facilita mover segmentos (fase 6).

## D-08 · 28/10/2026 · Histéresis de velocidad 0,3 / 0,5 kn en el muestreo
- **Decisión:**
  - un buque parado pasa a «en movimiento» con ≥ 0,5 kn;
  - uno en movimiento pasa a «parado» con < 0,3 kn.
  - El cambio de estado se guarda siempre, aunque llegue a menos de 10 s del guardado anterior: queda pendiente y se guarda con el mensaje siguiente.
- **Alternativas:** un único umbral de 0,5 kn; una histéresis de 0,5 / 1,0 kn (primera versión).
- **Motivo:**
  - Con un único umbral, un buque atracado cuya velocidad «tiembla» alrededor de 0,5 kn dispararía un guardado en cada mensaje.
  - Con 0,5 / 1,0 kn, un desatraque lento (0,5–1,0 kn, con remolcadores) no se registraba como evento y la hora de salida quedaba sesgada hacia tarde.
  - 0,5 kn coincide con el umbral de «atracado» del análisis de escalas.

## D-09 · 28/10/2026 · Revisión adversarial del código antes de desplegar
- **Decisión:** antes de dejar el Collector capturando 24/7, revisarlo con varios revisores automáticos independientes. Cada uno se centró en un aspecto: captura, robustez, base de datos, API y calidad del dato. Después, un verificador escéptico intentó refutar cada hallazgo ejecutando pruebas.
- **Resultado:**
  - 1.ª ronda: 25 hallazgos, de los que se confirmaron 22 (1 de gravedad alta: conexión que podía quedarse colgada sin capturar) y se refutaron 3.
  - 2.ª ronda, de verificación de las correcciones: 13 resueltas del todo, 6 parciales y 11 problemas nuevos (2 de gravedad alta en el reintento de escrituras).
  - Todo quedó corregido y cubierto por tests automáticos: 56 en total.
- **Alternativas:** solo tests escritos por el autor.
- **Motivo:** cada dato perdido es irrecuperable. Los fallos de robustez (cortes de red, base bloqueada, disco lleno) no aparecen en una prueba corta, pero sí en 6 meses de funcionamiento.

## D-10 · 28/10/2026 · Las posiciones sin hora de la fuente se descartan
- **Decisión:**
  - Se guarda la hora AIS que da la fuente y, aparte, la hora de recepción.
  - Las posiciones sin hora, con más de 15 min de antigüedad o más de 2 min en el futuro se descartan y se cuentan en el registro de sucesos.
  - Esas posiciones tampoco cuentan como cobertura.
- **Alternativas:** usar la hora de recepción cuando falte la de la fuente.
- **Motivo:** OpenSeaFeed reenvía las últimas posiciones conocidas al conectar. Sin la hora original, una posición antigua pasaría por actual y falsearía las horas de llegada y salida.

## D-11 · 29/10/2026 · Máquina Ampere A1 (ARM) en lugar de E2.1.Micro
- **Decisión:**
  - Máquina VM.Standard.A1.Flex con 1 OCPU, 6 GB de RAM y Ubuntu 24.04 Minimal (aarch64), en Oracle Madrid (eu-madrid-1).
  - Cuenta pasada a pago por uso, con alerta de presupuesto de 1 €.
  - Collector `VALENCIA-01` capturando desde el 29/10/2026 a las 19:33 UTC.
- **Alternativas:** VM.Standard.E2.1.Micro (1 GB de RAM); esperar a que haya capacidad.
- **Motivo:**
  - Al crear la E2.1.Micro, Oracle respondió «Out of capacity», y Madrid solo tiene una zona de disponibilidad.
  - La A1 también es Always Free (hasta 2 OCPU y 12 GB en total) y tenía capacidad.
  - El código es Python puro y funciona igual en ARM: los 56 tests pasan en el servidor.
  - Con 1 OCPU y 6 GB se usa la mitad de lo gratuito y queda margen para un segundo Collector.
- **Nota:** al pasar a pago por uso, Oracle retiene temporalmente 100 USD (unos 93 €) en la tarjeta para verificarla y los libera después ([documentación oficial](https://docs.oracle.com/iaas/Content/Billing/Tasks/changingpaymentmethod.htm)).

## D-12 · 29/10/2026 · Visor web servido por el propio Collector
- **Decisión:**
  - El visor es una página web (HTML + JavaScript + Leaflet 1.9.4) que sirve el
    Collector en `/`. Se abre por el túnel SSH con `deploy/abrir_visor.ps1`.
  - La página no contiene datos: los pide a la API con el token.
  - Leaflet se incluye dentro del proyecto (`viewer/vendor`), comprobado con su
    huella SHA-256 oficial, en lugar de cargarlo desde una CDN.
- **Alternativas:** aplicación de escritorio como la del tutor (WPF); una web
  aparte en GitHub Pages; frameworks como React.
- **Motivo:**
  - No hay que instalar nada: sirve cualquier navegador.
  - Los datos nunca salen a Internet: solo viajan por el túnel cifrado.
  - Con JavaScript sencillo, sin frameworks, el código se puede leer y
    defender.
  - Al no usar una CDN (un servidor externo que reparte librerías), el visor no
    depende de terceros, salvo para las teselas del mapa de OpenStreetMap.

## D-13 · 29/10/2026 · Cambios de zona aplicados con recarga ordenada en caliente
- **Decisión:**
  - Al crear, editar, activar o desactivar una zona, se valida y se escribe su
    `zone.json`. Después el Collector se para de forma ordenada (guardando todo)
    y vuelve a arrancar dentro del mismo proceso, en 1–2 s.
  - La pausa queda registrada como hueco `maintenance` y el cambio de geometría
    como suceso `zone_config_changed`, con la versión anterior y la nueva.
  - Los cambios solo se aceptan con el token en la cabecera HTTP, no en la
    dirección web.
- **Alternativas:** cambiar cada pieza en marcha (suscripciones, trabajadores,
  bases) sin parar; obligar a reiniciar el servicio a mano.
- **Motivo:**
  - La recarga reutiliza el arranque y la parada, que ya están probados
    (reinicio de la máquina, cortes de red), en lugar de añadir lógica nueva y
    delicada.
  - Una pausa de 1–2 s, registrada, es aceptable para cambios que se hacen muy
    pocas veces.
  - Exigir el token en la cabecera impide que otra página abierta en el
    navegador pueda modificar las zonas.
- **Límites:** rectángulo envolvente de 25 grados² como máximo, 200 vértices y
  ningún polígono que se cruce consigo mismo. Una zona enorme saturaría la
  máquina, y un polígono «en lazo» no delimita un área con sentido.

## D-14 · 01/11/2026 · Cierre de segmentos con el Collector parado (recarga ordenada)
- **Decisión:**
  - Al acabar el periodo, el Collector pide una recarga como la de las zonas
    (D-13).
  - Con todo parado y ningún archivo abierto:
    1. cierra `current.db` (huecos cerrados, sin diario WAL);
    2. lo renombra a `archive/`;
    3. lo comprueba y calcula su huella SHA-256;
    4. lo anota en el catálogo;
    5. crea un `current.db` nuevo.
  - Si el proceso se corta a mitad, el siguiente arranque termina lo que falte.
  - La compresión y el movimiento los hace una herramienta aparte
    (`archive_tools`), nunca el Collector.
- **Alternativas:**
  - cambiar de archivo en marcha, con conexiones abiertas;
  - copiar `current.db` en lugar de renombrarlo;
  - comprimir dentro del Collector.
- **Motivo:**
  - Renombrar dentro del mismo disco es instantáneo y no deja nunca dos copias
    a medias.
  - Hacerlo con el Collector parado reutiliza el arranque y la parada, que ya
    están probados.
  - Comprimir 0,5 GB lleva segundos de CPU: es mejor no hacerlo en el programa
    que captura.
  - Medido el 01/11/2026 con datos reales: el cierre tarda 0,08 s y la
    compresión reduce el tamaño unas 3,2 veces.
- **Seguridad de los datos:** nada se borra sin comprobar antes que la copia es
  idéntica (misma huella SHA-256). Un archivo que no coincide con el catálogo
  nunca se borra solo: se avisa en el registro para revisarlo a mano.

## D-15 · 01/11/2026 · Método de escalas «escalas-v1»
- **Decisión:**
  - Cada posición de un buque de carga ≥ 100 m se clasifica en tres estados:
    - **atracado:** dentro del recinto portuario y SOG ≤ 0,5 kn;
    - **esperando:** fuera del recinto y SOG ≤ 1 kn;
    - **navegando:** el resto.
  - **La escala:**
    - empieza en la primera espera, o en el atraque si el buque entra directo;
    - termina al salir del recinto;
    - un cambio de muelle no la corta.
  - **Los tiempos:**
    - espera = tiempo parado fuera hasta arrancar hacia el puerto;
    - estancia = del atraque al desatraque;
    - terminal = la del recinto donde pasó más tiempo atracado.
  - **La calidad de cada escala:**
    - DUDOSA si no se vio la llegada o la salida (sin un punto en movimiento a
      menos de 1 h), si los huecos de zona suman 15 min o más, si el buque pasó
      más de 2 h sin señal o si estuvo menos de 2 h atracado;
    - EXCLUIDA si no atracó o esperó más de 10 días;
    - EN CURSO si aún no ha terminado.
  - Las estadísticas usan solo las OK.
- **Alternativas:**
  - usar el estado AIS («fondeado», «amarrado»), que lo escribe la
    tripulación y a menudo está mal;
  - contar como espera desde la entrada en la zona;
  - incluir las escalas dudosas.
- **Motivo:**
  - La velocidad la mide el GPS y no depende de nadie.
  - 0,5 kn coincide con el umbral del muestreo (D-08), así que el cambio a
    «atracado» queda registrado al momento.
  - Separar OK, DUDOSA y EN CURSO permite decir con honestidad qué se sabe y
    qué no.
  - Un hueco de segundos (un reinicio) no cambia ninguna hora, porque un buque
    parado se guarda cada 10 min.
- **Parámetros** editables en `subzones.geojson` (`method`). Cada escala guarda
  la versión del método con la que se calculó.

## D-16 · 01/11/2026 · Subzonas dibujadas a partir de los datos
- **Decisión:**
  - Los recintos de las terminales y el fondeadero se dibujan donde se pararon
    de verdad los buques de carga entre el 29/10 y el 01/11/2026.
  - El nombre de cada terminal sale de los rótulos de OpenStreetMap y de las
    navieras que atracan en ella:
    - MSC en MSC Terminal;
    - CMA CGM, Evergreen y ZIM en CSP (COSCO);
    - Maersk y Hapag-Lloyd en APM.
  - Se guardan en un GeoJSON editable. Si se redibujan, `analysis.db` conserva
    la versión anterior con su fecha de fin.
- **Alternativas:**
  - copiar polígonos de OpenStreetMap (Overpass no respondía el 01/11/2026 y
    sus polígonos son de tierra, no de la línea de atraque);
  - dibujarlos a mano sobre el plano del puerto.
- **Motivo:**
  - Lo que importa es dónde paran los barcos, y eso lo dicen los propios datos.
  - Que cada naviera atraque en «su» terminal confirma a la vez los datos y las
    etiquetas.
  - APM queda marcada [VERIFICAR] hasta contrastarla con el plano oficial.

## D-17 · 06/11/2026 · Recinto de APM redibujado sobre imagen de satélite
- **Decisión:**
  - El recinto `T-APM` pasa de un rectángulo de unos 430 × 500 m, que solo cubría
    la punta del espigón, a **todo el espigón de contenedores de la dársena
    norte**. Incluye un margen de agua a cada lado para los buques atracados.
  - Se dibujó sobre la imagen de satélite de Esri World Imagery, con los puntos de
    atraque reales del 29/10 al 06/11/2026.
  - El cambio solo afecta a `subzones.geojson`. `analysis.db` se rehízo sola y
    conserva el recinto anterior en su historial, con fecha de fin. En el servidor
    queda además una copia del archivo anterior,
    `subzones.geojson.antes-apm-2026-11-06`.
- **Motivo:**
  - Una infografía aportada por el autor sitúa APM en ese espigón (zona azul
    claro).
  - En él atracan los buques de Maersk y Hapag-Lloyd. Con el rectángulo antiguo,
    BARCELONA MAERSK y MAERSK NORFOLK contaban como «otros muelles».
- **Efecto con los datos hasta el 06/11/2026:**
  - Escalas de APM: de 5 a 19 (de 4 a 11 OK).
  - Escalas en «otros muelles»: de 25 a 11.
  - Escalas OK en terminales de contenedores: de 36 a 43.
- **Alternativas:**
  - Mantener el rectángulo pequeño: dejaba fuera buques de Maersk.
  - Esperar al plano oficial: retrasaba el análisis.
  - Polígonos de OpenStreetMap: Overpass seguía sin responder.
- **Pendiente:**
  - Confirmar con el plano de la Autoridad Portuaria si la cara oeste de la punta
    es de APM [VERIFICAR].
  - Revisar si buques pequeños o de carga rodada (ELBIA, MSM DON, ECO PONENTE)
    deben contar como escalas «de contenedores».

## D-18 · 08/11/2026 · Zona de APROXIMACIÓN (opción A completa) con muestreo grueso
- **Decisión:**
  - Segunda zona `APROXIMACION`: rectángulo 37,0–42,0 N; 3,5 W–2,9 E (≈150 NM
    alrededor de València, 32 grados²), **sin recortar**: incluye Barcelona,
    Cartagena, Alicante, Ibiza y Palma, que es donde se capta la ETA con antelación.
  - Muestreo: 1 posición cada 30 min en marcha y 1 cada 60 min parado, más los
    eventos (arranca/para y cambio de estado AIS), con la misma histéresis que
    VALENCIA (D-08). **Todos** los cambios de destino, calado y ETA (mensaje AIS 5)
    se guardan siempre, como en VALENCIA.
  - VALENCIA no cambia: cada zona tiene su base, su muestreo y su cálculo; las
    escalas (`escalas-v1`) solo leen VALENCIA.
  - Cambios de código para hacerlo posible: el editor de zonas acepta el muestreo
    (validado), el límite de tamaño pasa de 25 a 40 grados², y VALENCIA es la zona
    por defecto de forma explícita en la API, el visor, el cuadro de escalas y el
    recálculo de escalas (una zona sin terminales no da error ahí).
  - Desplegada el 08/11/2026 a las 17:04 UTC con recarga ordenada (D-13).
- **Alternativas:**
  - opción 0 (sin cambios): solo horizontes de 0–2 h para 7c.1;
  - opción B (Mediterráneo occidental, ≈300 NM): más del doble de mensajes y supera
    el límite de 40 grados²;
  - recortar el rectángulo a mar abierto: perdería las «islas» de cobertura donde
    sí se oye a los buques.
- **Motivo:**
  - 7c.1 necesita la ETA declarada 6–72 h antes de llegar, y 7c.3 la velocidad de
    aproximación. Con la zona VALENCIA solo se ve el último ≈1 h.
  - Prueba de 1 h del 08/11/2026 (15:28–16:28 UTC, METODO.md §11): 16.065 mensajes/h,
    967 buques, 3.359 mensajes AIS 5/h, alcance de hasta 189 NM; 0,45–1,1 GB/año.
  - Los datos no se recuperan hacia atrás: cuanto antes, más semanas de horizontes
    largos.
- **Comprobaciones:**
  - Test que simula un buque en las dos zonas: VALENCIA guarda exactamente lo mismo
    (posiciones, ETA y cobertura) con y sin la zona nueva.
  - Los repetidos de aisstream no los causa el solape: el servidor, solo con
    VALENCIA, contó 2.245 mensajes/h frente a 2.249 en la prueba.
  - Vigilancia de 30 min tras desplegar (17:05–17:35 UTC frente a 16:33–17:03 UTC):
    VALENCIA 1.748 mensajes frente a 1.776 y 324 posiciones frente a 327; sin
    huecos ni errores. APROXIMACION: 296 posiciones y 269 cambios de
    destino/calado/ETA en la media hora.
  - Los cambios de zona y de muestreo solo se aceptan con el token en la cabecera
    HTTP; la API escucha solo dentro de la máquina (túnel SSH). Comprobado en el
    servidor: sin token o con el token en la URL responde 401.
- **Cómo desactivarla en un minuto, conservando los datos:** botón «Desactivar» del
  editor de zonas o `POST /api/zones/APROXIMACION/deactivate` con el token. Las
  copias diarias y el archivo de segmentos la incluyen sin cambios (recorren todas
  las zonas).

## D-19 · 11/11/2026 · Método de escalas «escalas-v2»: completar con la zona de aproximación
- **Decisión:**
  - La trayectoria de cada buque se completa con las posiciones de `APROXIMACION` que
    están fuera del rectángulo VALENCIA y dentro del área de espera ampliada
    (39,25–39,60 N; 0,36 W–0,25 E). Todo lo demás es igual que en `escalas-v1` (D-15).
  - **Periodo de las esperas: opción A, decidida por Marcos el 11/11/2026.** Las
    estadísticas de espera usan solo las escalas que empiezan desde el **08/11/2026 a
    las 17:05 UTC**. La zona de aproximación arrancó a las 17:04:40 UTC; el corte se
    fija en el minuto siguiente, ya completo (parámetro `wait_stats_from`). Antes no
    había zona de aproximación. Las escalas anteriores siguen valiendo para contar
    escalas, medir la estancia y analizar la ETA.
  - La espera se sigue midiendo desde la primera parada hasta el arranque definitivo
    hacia el puerto, con los desplazamientos entre paradas incluidos.
  - En 7c.1, la llegada de referencia `AGUAS` pasa a llamarse `ZONA_ESPERA`.
  - Parámetros en `subzones.geojson` (`method`): `version`, `fill_zone`,
    `fill_box_east` y `wait_stats_from`. Con `fill_zone: null` el resultado es el de
    `escalas-v1`, que se conserva para comparar. El archivo de ejemplo del repositorio
    sigue en `escalas-v1`; los parámetros de v2 se ponen en el servidor al desplegar.
- **Alternativas:**
  - ampliar el rectángulo VALENCIA al este: cambiaría la captura y sus resultados;
  - usar todas las escalas marcando las anteriores al 08/11 (opción B), o usarlas solo
    para contar (opción C): mezclan esperas bien medidas con esperas recortadas;
  - rellenar con toda la zona de aproximación: contaría como espera en València a
    buques parados en Castellón, Ibiza o Barcelona.
- **Motivo:**
  - El borde este de VALENCIA (0,00°) corta la zona donde los portacontenedores
    esperan a la deriva. `escalas-v1` daba escalas dudosas (12 de 15) y, peor, escalas
    OK con la espera recortada: el error siempre acorta la espera, nunca la alarga.
  - Comprobado buque a buque con posiciones, velocidad y ETA declarada (METODO.md): la
    ETA de la tripulación coincide con la llegada a la zona de espera.
- **Comprobaciones:**
  - 6 tests nuevos (129 en total): sin relleno, idéntico a `escalas-v1`; buque a la
    deriva al este; buque parado en Castellón o más allá de 0,25 E, que no cuenta;
    periodo de las esperas; errores de configuración.
  - Ensayo de solo lectura con datos reales (hasta el 11/11 a las 19:03 UTC): las
    escalas con atraque anterior al corte salen iguales en las dos versiones; de las 11
    que empiezan después, 4 usan posiciones de aproximación y ninguna es dudosa.
- **Desplegado el 11/11/2026 a las 19:09 UTC:** reinicio ordenado de menos de 1 s
  (anotado en el registro de sucesos como parada y arranque; al durar menos de 1 s no
  genera hueco). Copia del archivo anterior en el servidor:
  `subzones.geojson.antes-escalas-v2-2026-11-11`. Tras el despliegue, el servidor da
  las mismas cifras que el ensayo y la captura sigue sin errores.
- **Primeras cifras con `escalas-v2` (11/11/2026 a las 19:23 UTC, escalas de
  portacontenedores iniciadas desde el corte):** 12 escalas, 7 OK y 5 en curso. Espera
  de las 7 OK: mediana 7,1 h y media 13,3 h; entre las 6 que esperaron, media 15,5 h y
  mediana 13,4 h. CSP aún no tiene ninguna escala OK en el periodo. Son 3 días de
  datos: comprobación del método, no resultado.
- **Cuadro de escalas adaptado (11/11/2026):** el método se ve arriba, hay una columna
  «Para la espera» y las terminales sin escalas en el periodo lo dicen expresamente.
- **Pendiente:** decidir el umbral mínimo de 1 h para contar una espera; confirmar con
  el tutor el periodo de las esperas y la fecha de corte.

## D-20 · 15/11/2026 · `eta-v1` aprobado como provisional, con 4 cambios
- **Aprobado por el tutor el 02/12/2026** (fuente: `00_estado_TFG.md`), con la condición de dejar
  documentado en qué se basa cada regla y por qué. Cumplida el 16/12/2026 con la tabla
  «Justificación de cada regla» de METODO.md (7c.1).
- **Decisión (de Marcos):** se aprueba el método
  `eta-v1` de METODO.md (7c.1) como provisional y se programa, porque solo lee datos y
  se puede recalcular. Cambios:
  1. **Indicador «última ETA»:** la última ETA válida emitida antes de la llegada real,
     con los mismos filtros, presentada junto a los horizontes fijos y con su antelación.
  2. **Banda de ±0,5 h:** `bandas_h` pasa de [1, 2, 6] a [0,5, 1, 2, 6].
  3. **RMSE** entre los indicadores.
  4. **Signo explícito:** e = ETA − llegada real (positivo = llegó antes), como Rosa et
     al. (2026); la fórmula del sesgo de Chu et al. (2024, ec. 5) usa el signo contrario.
  - Se mantiene la definición principal `ZONA_ESPERA`.
  - Comprobados en el BOE (BOE-A-2021-18011) el límite este de la Zona II
    (0° 12,714′ W) y el punto recomendado de embarque de prácticos (39° 25,188′ N
    0° 15,903′ W), que queda solo como referencia.
- **Motivo:** revisión bibliográfica del 15/11/2026. Rosa et al. (2026) comparan la
  última ETA con la entrada en la jurisdicción del puerto (antes de fondear) y usan
  ±30 min (criterio de Michaelides et al., 2019) y porcentajes por categorías, porque la
  media engaña con errores asimétricos. Chu et al. (2024) comparan con la llegada a aguas
  de Hong Kong por tramos de antelación, con ±1 h, RMSE, MAE y sesgo. Las dos
  definiciones coinciden con `ZONA_ESPERA`.
- **Programación:** `collector/eta_accuracy.py`, tabla `eta_obs` en `analysis.db`,
  `GET /api/eta_accuracy` (JSON y CSV) y apartado nuevo en `/escalas`; parámetros en
  `parametros_7c.json`. 10 tests nuevos (139 en total). No toca la captura ni las tablas
  existentes.
- **Hallazgo del ensayo (15/11/2026):** la regla aprobada de «ETA caducada» (pasada más
  de 1 h antes de *t_ref*) excluye a los buques que llegan con más de 1 h de retraso en
  los horizontes de 0–1 h y deja `ATRAQUE` casi sin casos (82–85 % caducadas). Está
  programada la alternativa «caducada si ya había pasado al emitirla»
  (`caducada_referencia: "emision"`), que cambia 901 de 4104 casos.
- **Decisión de Marcos del 15/11/2026; regla de caducidad confirmada por el tutor el 16/12/2026**
  (según Marcos: «emisión» como principal y «t_ref» como sensibilidad):
  - **Regla principal de caducidad: «emisión»** (caducada solo si la ETA ya había pasado
    más de 1 h cuando el buque la emitió). No excluye los retrasos y es comparable con
    Rosa et al. (2026) y Chu et al. (2024).
  - **La regla anterior («t_ref») queda como análisis de sensibilidad**, calculada siempre
    y visible en el cuadro de mando.
  - **Cifras principales:** mediana y % dentro de ±0,5, ±1, ±2 y ±6 h. MAE y RMSE en
    segundo plano.
  - **Revisión manual** de los casos con error de más de 24 h (lista en el cuadro y en
    `/api/eta_accuracy?format=csv&tabla=revision`), para ver si son retrasos reales o
    ETA olvidadas.
- **Desplegado el 15/11/2026 a las 19:05 UTC** (reinicio ordenado; la captura sigue sin
  errores). Lista de revisión guardada en `informes/eta_revision_24h_2026-11-15.csv`.
- **Pendiente:** ~~visto bueno del tutor~~ (02 y 16/12/2026); ~~revisar a mano los
  casos de más de 24 h~~ (15/11/2026, D-21); gráfico del error por horizonte y capa del punto de embarque de
  prácticos en el visor.

## D-21 · 15/11/2026 · `escalas-v3` aprobado en parte; reglas nuevas de `eta-v1`
- **Actualización:** programado y desplegado el 15/11/2026 (D-22). Las reglas de `eta-v1` quedan
  **aprobadas por el tutor el 02/12/2026** (fuente: `00_estado_TFG.md`), con la condición de
  documentar el método (hecho: METODO.md, «Justificación de cada regla»).
- **Decisión de Marcos (entonces sin programar; el método se congelaría al decidir el umbral):**
  - `escalas-v3`: la espera **sigue viva** mientras el buque esté en el área de espera; se **unen
    las esperas partidas** (una escala «sin atraque» con la siguiente del mismo buque si empieza en
    menos de 72 h y no hay indicios de otro puerto entre medias); **área de espera de 25 NM** desde
    la bocana, sin Sagunto.
  - **La espera se desdobla** en «en fondeadero» (dentro de los fondeaderos oficiales de la
    Resolución de la APV de 10/11/2020, BOE-A-2020-15569; comparable con la APV) y «total en el área
    de espera».
  - `eta-v1`: estado **`ESCALA_ANTERIOR`** (la ETA es de la escala anterior del mismo buque) y
    categoría **«ETA de atraque»**, contada y no descartada.
- **Motivo:** la revisión de los 9 casos de más de 24 h y el ensayo de v2 frente a v3 (METODO.md;
  `informes/revision_eta_24h_fichas_2026-11-15.md`). `escalas-v2` partía en dos las esperas de los
  buques que merodean y subestimaba la espera (p. ej., MSC ANZIO II, 0 h en lugar de 43 h). Con v3 y
  las reglas nuevas, 7 de los 9 errores de ETA de más de 24 h desaparecen.
- **Pendiente:** el **umbral de espera**. Marcos no acepta 3,9 kn tal cual, porque sospecha que se
  cuenta la frenada de llegada. En el ensayo de la regla con histéresis (empieza con < 1 kn o
  «fondeado» y continúa a < 3,9 kn en el área; `informes/umbral_espera_ensayo_2026-11-15.md`), la
  frenada pesa poco (0,3–0,7 h por buque) y la diferencia con la APV se debe al lugar: los buques
  grandes esperan a la deriva fuera de la Zona II (0 de 8 entra en un fondeadero oficial). También
  queda pendiente el umbral mínimo de 1 h.

## D-22 · 15/11/2026 · `escalas-v3` congelado
- **Decisión de Marcos: método congelado. A partir de ahora solo se corrigen errores; no se
  cambian reglas.** `escalas-v3` queda así:
  - **Espera con histéresis:** empieza cuando el buque, dentro del área de espera, va a < 1 kn o
    declara «fondeado» (a < 3,9 kn); continúa mientras siga en el área a < 3,9 kn.
  - **Área de espera:** mar a menos de 25 NM de la bocana (39,44 N; 0,31 W), fuera del recinto y sin
    el círculo de 3 NM alrededor del puerto de Sagunto. La espera sigue viva mientras el buque esté
    en el área; solo termina si pasa más de 12 h fuera de ella.
  - **Unión de esperas partidas:** una escala «sin atraque» se une con la siguiente del mismo buque
    si empieza en menos de 72 h y no hay indicios de otro puerto entre medias (otro destino
    declarado, o parado y «fondeado» o «amarrado» fuera del área según la zona de aproximación).
  - **Mínimo de 1 h:** una espera de menos de 1 h cuenta como «sin espera». Sensibilidad: ≥ 3 h.
  - **Sensibilidad del umbral:** se calculan también las reglas de 1,0 kn y de 3,9 kn (las dos sin
    histéresis) y se muestran al lado.
  - **Dos esperas siempre:** «en fondeadero oficial» (tiempo dentro de los fondeaderos norte y sur de
    la Resolución de la APV de 10/11/2020, BOE-A-2020-15569) y «total en el área de espera».
  - **Indicador descriptivo de «merodeo lento»:** horas en el área a 1–3,9 kn, sin bajar de 1 kn,
    antes de la llegada (como mucho 72 h). No se suma a la espera.
  - Se descarta la variante «histéresis + merodeo sostenido de 2 h».
- **Motivo:** ensayos del 15/11/2026 (METODO.md, apartado `escalas-v3`;
  `informes/umbral_espera_ensayo_2026-11-15.md`). La histéresis quita la frenada de llegada y los
  falsos inicios sin perder las esperas a la deriva. La espera en fondeadero oficial es comparable
  con la APV.
- **Programado y desplegado el 15/11/2026 a las 20:02 UTC** (`collector/escalas_v3.py`; 151 tests,
  todos en verde antes de desplegar). `eta-v1` se recalcula con las llegadas de `escalas-v3` y con
  `ESCALA_ANTERIOR` y «ETA de atraque». En el servidor se guardaron copias de `subzones.geojson` y
  `parametros_7c.json` (`*.antes-escalas-v3-2026-11-15`). Los resultados del servidor coinciden con
  los del ensayo.

## D-23 · 08/12/2026 · Visor: buques visibles hasta 60 min después de su última posición
- **Decisión:** el mapa del visor muestra cada buque hasta 60 min después de su última posición
  (antes, 20 min), lo atenúa a partir de 30 min (antes, 15 min) y pone «hace X min» en la etiqueta
  a partir de 5 min.
- **Motivo:** dentro del puerto a los buques atracados se les recibe de media cada ≈ 18 min (desde el
  04/11/2026; el 46 % de las veces, más de 20 min), así que desaparecían y volvían a aparecer en el
  mapa. Solo cambia la vista: la captura, las escalas y las esperas no cambian.
- **Desplegado el 08/12/2026** (solo `viewer/app.js`, sin reiniciar el servicio; copia en el servidor:
  `app.js.antes-ventana60-2026-12-08`). 151 tests en verde.

## D-24 · 13/12/2026 · Nueva fuente: Open Waters AIS (sustituye a OpenSeaFeed y a aisstream)
- **Situación:** OpenSeaFeed no envía datos desde el 03/12/2026 a las 08:57 UTC (su servidor de
  datos no responde; sin aviso público). aisstream.io anuncia en su GitHub que cierra el
  **31/12/2026** y ya no admite altas. Sin hacer nada, la captura se quedaría sin fuentes el
  01/01/2027.
- **Decisión:** añadir **Open Waters AIS** (`collector/sources/openwaters.py`, fuente número 3),
  red abierta que junta antenas de voluntarios, AISHub y (hasta su cierre) aisstream.io.
  - WebSocket `/v1` sin clave (nivel anónimo, gratis para uso no comercial: 2 conexiones,
    20 mensajes/s y 100 grados²; las dos zonas ocupan ≈ 32 grados²). Ficha personal opcional
    (`OPENWATERS_API_KEY`).
  - Se **descartan los mensajes que Open Waters reenvía de aisstream**, para que las fuentes sean
    independientes y la comparación mida lo que quedará tras el cierre.
  - aisstream y OpenSeaFeed se mantienen configuradas: aisstream hasta su cierre (dos semanas de
    solape para comparar) y OpenSeaFeed por si vuelve (se reconecta sola).
  - Corrección de los huecos de zona: una fuente añadida a mitad de la captura cuenta como «sin
    datos» antes de su primer dato, para que los huecos de zona antiguos no desaparezcan.
- **Motivo:** prueba de 5 min del 13/12/2026 desde el PC: en VALENCIA, ≈ 2.400 mensajes/h sin
  contar los de aisstream (AISHub y voluntarios), frente a ≈ 1.600/h que llegan ahora de
  aisstream directo; prueba de 2 min con el código nuevo: 601 mensajes útiles, retraso de las
  posiciones de mediana 0 s y p90 111 s (AISHub va ≈ 1 min por detrás).
- 164 tests en verde (también en el servidor). **Desplegado el 13/12/2026 a las 15:21:44 UTC**
  (corte de 1 s por el reinicio; copias en el servidor: `antes-openwaters-2026-12-13.tgz` y
  `zone.json.antes-openwaters-2026-12-13`). Vigilado 30 min: en VALENCIA, Open Waters 1.086
  mensajes (≈ 2.250/h, 29,5 buques/min) frente a aisstream 813 (≈ 1.680/h, 24,8 buques/min); en
  APROXIMACION, 8.295 frente a 4.299. Una desconexión de Open Waters de 11 s (código 1006), con
  reconexión automática; los huecos de zona antiguos se conservan.
- **Citar siempre las fuentes** en la memoria, figuras e informes (petición de Marcos), con la
  frase de LIMITACIONES.md («Licencias de Open Waters»). Solo cifras agregadas y figuras.

## D-25 · 16/12/2026 · Revisión antes del cierre de aisstream: hallazgos y propuestas (sin decidir)
- **Qué es:** revisión de solo lectura pedida por Marcos. No se ha cambiado ni desplegado nada.
  Detalle y cifras: `informes/2026-12-16_revision_fuentes_huecos.md`.
- **Decidido:** la regla de caducidad «emisión», con «t_ref» como sensibilidad, queda confirmada por el
  tutor (ver D-20).
- **Pendiente del «sí» de Marcos:**
  1. **ETA vacías de Open Waters.** Propuesta: al leer los datos en `eta-v1`, un mensaje sin ETA con el
     mismo destino y calado no borra la ETA anterior. Alternativa: hacerlo al guardar
     (`add_voyage`), que toca la captura y no arregla lo ya guardado. Efecto medido: de 5 a 10 casos
     a 12 h.
  2. **Recinto de MSC.** Contiene el Muelle de Costa, que es de CSP según la Autoridad Portuaria; 78 de
     129 escalas figuran en CSP en ValenciaportPCS. Propuesta: dividirlo con el plano oficial delante y
     recalcular. Es corregir un error, no cambiar una regla de `escalas-v3` (D-22). Corrige también el
     motivo de D-16: que cada naviera atraque en «su» terminal no se cumple para MSC.
  3. **`supervivencia-v1`** (Kaplan-Meier para las esperas sin terminar): propuesta en METODO.md.
  4. **Vueltas al fondeo:** decidir si la segunda espera de una misma visita cuenta como espera de
     puerto (19 casos).
- **Detalle menor:** el aviso de `collector/eta_accuracy.py` todavía dice que falta el visto bueno del
  tutor. Conviene cambiar el texto en el próximo despliegue.
