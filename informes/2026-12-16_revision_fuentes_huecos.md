# Revisión antes del cierre de aisstream: fuentes, huecos, esperas y terminales (16/12/2026)

Consultas de **solo lectura**. Salvo que se diga otra cosa, las cifras están calculadas el 16/12/2026
con datos hasta las 20:10 UTC. Horas en UTC. **Cifras provisionales, no citables todavía.**

## Resumen

**Lo que está bien**
- **Open Waters basta para las escalas y las esperas.** En los tres días de solape, solo con Open
  Waters salen las mismas 37 escalas de portacontenedores y casi las mismas horas de espera.
- **Los huecos de zona no afectan a ninguna escala.** Son paradas de 1 a 24 segundos por reinicios.
- **El sistema detecta bien las escalas.** El 97 % de las que publica ValenciaportPCS (351 de 362) está en
  nuestros datos, y la hora de salida difiere en 6,5 minutos (mediana).

**Lo que falla**
- **La ETA queda más floja sin aisstream.** Open Waters trae ETA, pero en menos mensajes, y una de sus
  redes manda los datos del viaje **sin la ETA**. Nuestro sistema guarda ese vacío como si el buque la
  hubiera borrado. Con Open Waters solo, los casos a 12 h bajan de 5 a 3, y a 6 h, de 8 a 5.
- **El recinto de la terminal MSC está mal dibujado (lo más importante).** Incluye el Muelle de Costa,
  que es oficialmente de CSP. De las 129 escalas que asignamos a MSC, el portal sitúa 78 en CSP.
  **Las esperas totales no cambian, pero las cifras por terminal no se deben usar todavía.**

**Lo que tienes que decidir**
1. Si se arregla la ETA vacía (cambio pequeño, antes del 31/12).
2. Si se corrige el recinto de MSC. `escalas-v3` está congelado, pero esto es un error, no una regla nueva.
3. Si apruebas `supervivencia-v1` y cómo contar a los buques que vuelven a fondear a mitad de escala.

---

## Tarea 1. ¿Sirve Open Waters para todo el TFG?

**Respuestas en una línea**
1. **¿Trae ETA?** Sí, pero en bastantes menos mensajes que aisstream, y una parte llega sin la ETA.
2. **¿Qué se habría perdido?** Ninguna escala (37 de 37) y como mucho 0,7 h de espera en alguna; en ETA,
   unos pocos casos, sobre todo a 6 y 12 h.
3. **¿Se pierde algo en APROXIMACION?** En posiciones no: se ven más buques. En ETA sí: 788 cambios de
   viaje con ETA, frente a 1.790 de aisstream.
4. **¿Alternativas gratuitas?** Sí; la mejor es corregir primero nuestro tratamiento de la ETA vacía
   (ver el final de esta tarea).

### Mensajes, buques, retraso y cortes
Periodo: 13/12 15:22 a 16/12 20:10 (76,8 h). Open Waters, **sin** lo que reenvía de aisstream.

| | VALENCIA · aisstream | VALENCIA · Open Waters | APROX. · aisstream | APROX. · Open Waters |
|---|---|---|---|---|
| Mensajes por hora | 1.589 | 2.858 | 8.192 | 23.351 |
| Buques por minuto (media) | 23,4 | 30,7 | 113,9 | 217,6 |
| Buques distintos, 14 · 15 · 16/12 | 226 · 241 · 241 | 236 · 250 · 251 | 1.208 · 1.248 · 1.114 | 1.715 · 1.706 · 1.680 |
| De ellos, carga de 100 m o más | 23 · 29 · 29 | 25 · 30 · 30 | 99 · 100 · 76 | 123 · 121 · 116 |
| Retraso: mediana / p90 | 3 / 3 s | 94 / 219 s | 3 / 3 s | 78 / 219 s |
| Desconexiones (tiempo total) | 1 (14 s) | 22 (293 s) | 1 (14 s) | 22 (147 s) |

- *p90*: el 90 % de los mensajes llega con ese retraso o menos. Tres minutos y medio no importan para
  medir esperas de horas.
- El 16/12 solo llega hasta las 20:10. Los buques son los que tienen alguna posición **guardada** de esa
  fuente.

### Por tipo de mensaje (escucha en paralelo)
La base de datos solo guarda la primera fuente que trae cada dato, así que no sirve para comparar los
tipos de mensaje. Para eso se escucharon las dos fuentes a la vez desde el PC, sin tocar el servidor.

<!--ESCUCHA-->
Escucha del 16/12/2026, 20:11–21:49 UTC (98 minutos; **parcial**: se actualizará cuando acabe, a las 22:11).

| Por hora | VALENCIA · aisstream | VALENCIA · Open Waters | APROX. · aisstream | APROX. · Open Waters |
|---|---|---|---|---|
| Posiciones (tipos 1, 2, 3, 18, 19) | 783 | 2.439 | 4.067 | 24.654 |
| Datos del viaje (tipo 5: destino, ETA, calado) | 309 | 69 | 1.817 | 1.046 |
| Datos fijos (tipo 24, buques pequeños, sin ETA) | 509 | 0 | 2.000 | 2.563 |
| Mensajes de tipo 5 sin ETA | 82 de 505 | 16 de 113 | 219 de 2972 | 461 de 1710 |
| Portacontenedores con ETA recibida | 12 de 12 (100 %) | 9 de 12 (75 %) | 18 de 21 (86 %) | 17 de 21 (81 %) |
| Carga de 100 m o más con ETA recibida | 17 de 18 (94 %) | 14 de 18 (78 %) | 50 de 69 (72 %) | 47 de 69 (68 %) |

**De dónde salen los datos del viaje de Open Waters** (mensajes de tipo 5; entre paréntesis, los que llegan sin ETA):

| Red de origen | VALENCIA | APROXIMACION |
|---|---|---|
| Antenas de voluntarios («station») | 98 (7) | 1312 (123) |
| AISHub | 15 (9) | 137 (77) |
| Voluntarios por «udp» | 0 (0) | 261 (261) |

- *Portacontenedores*: buques que ya han atracado en una terminal de contenedores de València.
- El porcentaje es de los vistos **durante la escucha**, no de un día entero.
<!--/ESCUCHA-->

### Portacontenedores de 100 m o más con ETA cada día (base de datos)
Buques con alguna ETA **nueva** guardada ese día. Es un mínimo: solo se guardan los cambios, y solo de
la fuente que llega antes.

| Zona y día | Portacont. vistos | Con ETA: aisstream | Con ETA: Open Waters | Con ETA: las dos | ETA distintas por buque (las dos) |
|---|---|---|---|---|---|
| VALENCIA 14/12 | 21 | 33 % | 38 % | 62 % | 1,5 |
| VALENCIA 15/12 | 26 | 42 % | 58 % | 85 % | 1,6 |
| VALENCIA 16/12 (hasta 20:10) | 21 | 52 % | 48 % | 71 % | 1,4 |
| APROX. 14/12 | 44 | 55 % | 39 % | 73 % | 1,6 |
| APROX. 15/12 | 44 | 57 % | 59 % | 86 % | 1,8 |
| APROX. 16/12 (hasta 20:10) | 33 | 48 % | 45 % | 61 % | 1,6 |

- De casi todos (VALENCIA, 68 de 68; APROXIMACION, 120 de 121, sumando los tres días) se tenía alguna
  ETA de los siete días anteriores.
- El destino y el calado llegan siempre en las dos fuentes; lo que falta a veces es la ETA.

### Ensayo: las escalas y las ETA con cada fuente por separado
Portacontenedores con datos en el solape (13/12 15:22 a 16/12 20:10).

| | Las dos fuentes | Solo Open Waters | Solo aisstream (*) |
|---|---|---|---|
| Escalas (OK / dudosas / en curso) | 37 (26 / 2 / 9) | 37 (23 / 5 / 9) | 39 (2 / 27 / 10) |
| Atraques | 28 | 28 | 30 |
| Espera total | 515,2 h | 514,5 h | 471,5 h |
| ETA utilizables: última ETA | 20 | 19 | – |
| … a 12 h | 5 | 3 | – |
| … a 6 h | 8 | 5 | – |
| … a 2 h · 1 h · 0 h | 18 · 18 · 19 | 16 · 17 · 18 | – |

(*) **La columna de aisstream no es justa:** muchas de sus posiciones no se guardaron porque Open Waters
ya había traído una. No significa que aisstream funcione peor. No hay casos a 24 h con ninguna fuente.

### Error encontrado (descrito, no corregido)
- **Qué pasa:** en la escucha, la red «udp» de Open Waters mandó todos sus datos del viaje con destino y
  calado, pero sin ETA; AISHub, más de la mitad de las veces sin ella. En VALENCIA casi no llegaron mensajes de esas dos
  redes, así que allí la causa no está confirmada. El Collector lo guarda como un cambio y la ETA conocida queda vacía hasta el siguiente mensaje
  completo. Un solo buque acumuló así 236 cambios guardados en tres días.
- **Qué provoca:** casos `SIN_ETA` falsos en los horizontes fijos. Los cambios de viaje sin ETA en
  VALENCIA pasan de 10–33 al día a 71–112.
- **Corrección propuesta:** si llega un mensaje sin ETA con el mismo destino y calado, conservar la ETA
  anterior. Se puede hacer al guardar (`add_voyage`) o solo al leer en `eta-v1`. Es mejor **al leer**: no
  toca la captura y arregla también lo ya guardado.
- **Efecto medido:** con las dos fuentes, los casos a 12 h pasan de 5 a 10, y a 6 h, de 8 a 10. Con Open
  Waters solo, de 3 a 4 y de 5 a 6.

### Alternativas gratuitas (sin programar)

| Opción | A favor | En contra |
|---|---|---|
| **Corregir la lectura de la ETA** | Gratis, rápida, recupera casos ya guardados | No trae ETA nuevas |
| **Receptor propio cerca del puerto**, enviando a Open Waters | Trae todos los mensajes, con ETA. Da acceso de colaborador, y a AISHub si ve 10 buques o más y funciona el 90 % del tiempo | Hay que comprar un receptor USB y una antena, y tener un sitio con vistas al mar y conexión. Precio no comprobado |
| **ValenciaportPCS** (web pública) | Publica la llegada prevista oficial de cada escala, además de la terminal | Es otra ETA (la del consignatario, no la del AIS). Las condiciones para copiar datos de forma automática no están comprobadas |
| **OpenSeaFeed**, si vuelve | Ya está programada: se reconecta sola | Caída desde el 03/12, sin aviso |

AISHub directo no aporta nada sin receptor propio: Open Waters ya lo incluye, y de esa red llegan pocos
mensajes con ETA. Condiciones consultadas el 16/12/2026 en https://www.aishub.net/join-us y
https://openwaters.io/ais/alternatives/aisstream/.

---

## Tarea 2. Huecos de zona

*Hueco de zona*: ninguna fuente traía datos. Todos tienen el mismo motivo: parada ordenada del Collector
para actualizarlo.

| Zona | Inicio (UTC) | Duración | Portacontenedores en escala | Dato afectado |
|---|---|---|---|---|
| VALENCIA | 29/10 19:46:17 | 2 s | – (antes del 08/11) | – |
| VALENCIA | 29/10 19:46:41 | 24 s | – | – |
| VALENCIA | 29/10 20:20:11 | 1 s | – | – |
| VALENCIA y APROX. | 15/11 19:05:26 | 1 s | 24 (15 esperando, 9 atracados) | Ninguno |
| VALENCIA y APROX. | 15/11 19:08:10 | 1 s | 24 (los mismos) | Ninguno |
| VALENCIA y APROX. | 15/11 20:02:47 | 1 s | 23 (15 y 8) | Ninguno |
| VALENCIA y APROX. | 13/12 15:21:44 | 1 s | 16 (7 y 9) | Ninguno |

- **Escalas afectadas: 0.** Había buques en escala, pero ninguna entrada, atraque ni salida cae dentro de
  un hueco. Lo más cercano es una salida 5,7 minutos después. El error posible es de segundos.
- **Comprobación aparte:** desde el 08/11, en VALENCIA hay 17 minutos sin ningún mensaje de 54.905,
  siempre sueltos.
- **¿Por qué el visor decía 8 y aquí salen 7?** El octavo es el tiempo anterior a empezar la captura
  (28 y 29/10). No es un hueco de verdad.
- **Huecos de fuente:** una sola fuente deja de enviar mientras otra sigue. **No importan** mientras quede
  alguna. Casi todo ese tiempo es la caída de OpenSeaFeed; las 22 de Open Waters suman 5 minutos.
- **Desde el 01/01/2027 sí importarán:** con una sola fuente, cada corte de Open Waters será un hueco de
  zona. Los vistos hasta ahora duran 17 segundos como máximo.

---

## Tarea 4. Cómo comprobar las 10 escalas en ValenciaportPCS

Archivo: `../datos/validacion_pcs_10_escalas.csv` (4 de MSC, 3 de CSP y 3 de APM). En las 10, la terminal
del portal coincide con la nuestra.

1. Abre https://www.valenciaportpcs.net/portcalls/search/historic (pública, sin registro), elige mes y año
   y busca el buque por su nombre. Si hay varias escalas, coge la de la misma fecha.
2. Copia **«Salida»** en `salida_PCS`. Debe quedar a pocos minutos de nuestra `salida_utc`.
3. **La web muestra la hora de Madrid: resta 1 hora** para pasarla a UTC (en horario de invierno).
4. **No copies «Llegada» en `atraque_PCS`.** Es la llegada a aguas del puerto o al fondeo, no el atraque.
   Sin espera, nuestro atraque es unos 73 minutos posterior (mediana); con espera, horas o días. No he
   encontrado la hora de atraque en la tabla pública. Deja esa columna vacía o pide el dato al tutor; si
   quieres, apunta «Llegada» en `notas` para compararla con `entrada_area_utc`.

### Comprobación general con el portal (escalas desde el 01/11/2026)
- De 362 escalas de portacontenedores del portal, 351 están en nuestros datos. Faltan 11, de cuatro
  buques. Dos (VANTAGE, 99 m, y SVS VEGA, 91 m) quedan fuera por la regla de 100 m o más, y los otros dos
  (CARMEL I y MSC CLARITA III) no emiten su eslora.
- **Vueltas al fondeo.** En 19 casos contamos como escala nueva lo que para el portal es la misma: el buque
  atraca, sale a esperar y vuelve a atracar. Hay que decidir si esa segunda espera cuenta.

---

## Hallazgo: el recinto de la terminal MSC incluye un muelle de CSP

- **Documentos de la Autoridad Portuaria:** MSC Terminal tiene el Muelle Transversal de Costa (770 m). El
  **Muelle de Costa** (530 m) es de CSP, junto con Príncipe Felipe y Este. Fuentes:
  la ficha de CSP, que nombra sus tres muelles
  (https://www.valenciaport.com/servicio/noatum-container-terminal-valencia/), la de MSC
  (https://www.valenciaport.com/servicio/msc-terminal-valencia/) y el cuadernillo del puerto (versión 1.1,
  01/11/2023): https://www.valenciaport.com/wp-content/uploads/CUADERNILLO-VALENCIA-1.1.pdf
- **Nuestros datos:** de las 129 escalas en nuestro recinto MSC que están en el portal, 78 figuran en CSP
  y 51 en MSC. En el lado oeste (más allá de 0,327° O) son de CSP 61 de 72; en el resto, 17 de 57.
- **Por qué no se vio antes:** muchos buques de MSC atracan en el muelle de CSP (52 de esas 78 escalas). La
  regla «cada naviera va a su terminal» (D-16) no se cumple.
- **Sin resolver:** por qué 17 escalas del resto del recinto también figuran en CSP. Puede ser un cambio de
  muelle o que el portal dé la terminal contratada y no el muelle. No comprobado.

**Cuánto cambia** (escalas OK desde el 08/11 que están en el portal; media contando los 0):

| Terminal | Según nuestro recinto | Según el portal |
|---|---|---|
| MSC | 92 escalas, 10,8 h | 37 escalas, 10,2 h |
| CSP | 85 escalas, 36,1 h | 138 escalas, 25,2 h |
| APM | 62 escalas, 11,1 h | 64 escalas, 14,1 h |

**Confirmado con los planos oficiales** de 2018 y 2020
(https://www.valenciaport.com/wp-content/uploads/plano-puerto-Valencia-2018.pdf y
https://www.valenciaport.com/wp-content/uploads/Plano-puerto-Valencia-2020-web.pdf): el Muelle de Costa es el del fondo
de la dársena sur, en el oeste, con la terminal pública (hoy CSP) detrás; el Transversal de Costa es el de la
terminal MSC. No llevan coordenadas: el límite se puede trazar ajustando el plano al mapa.

**Corrección propuesta:** dividir el recinto por la línea del Muelle de Costa, con el plano oficial
delante, y recalcular. Afecta a todo lo que se dé por terminal, no a las esperas totales.

---

## Tarea 5. Esperas sin terminar (Kaplan-Meier, `supervivencia-v1`)

Reglas en METODO.md (propuesta, sin desplegar). Escalas iniciadas del 08/11 17:05 al 16/12 20:10 UTC.
**PROVISIONAL, no citable.**

![Curvas por terminal](2026-12-16_kaplan_meier_terminales.png)

*Datos AIS: ver «Fuentes» al final. La curva de CSP y la de MSC cambiarán al corregir el recinto.*

| Solo los que esperan 1 h o más | Esperas (sin terminar) | Mediana (IC 95 %) | Más de 12 h | Más de 24 h | Más de 48 h |
|---|---|---|---|---|---|
| **Total** | 191 (3) | **12,2 h** (10,5–15,4) | 51 % | 32 % | 20 % |
| MSC | 77 (0) | 8,0 h (5,5–10,8) | 30 % | 16 % | 6 % |
| CSP | 76 (1) | 25,1 h (16,0–38,6) | 74 % | 51 % | 32 % |
| APM | 37 (1) | 10,6 h (7,2–16,3) | 46 % | 23 % | 20 % |
| Eslora menor de 155 m | 58 (1) | 17,4 h (12,9–34,2) | 64 % | 43 % | 29 % |
| 155–192 m | 28 (2) | 42,7 h (14,3–53,8) | 75 % | 55 % | 47 % |
| 192–223 m | 20 (0) | 13,1 h (6,7–36,8) | 55 % | 35 % | 20 % |
| 223–287 m | 29 (0) | 11,1 h (6,5–16,5) | 45 % | 24 % | 10 % |
| 287–333 m | 27 (0) | 6,1 h (3,5–9,9) | 15 % | 4 % | 0 % |
| 333–368 m | 20 (0) | 9,7 h (3,6–15,9) | 45 % | 20 % | 0 % |
| 382 m o más | 9 (0) | 5,7 h (1,5–19,4) | 22 % | 11 % | 11 % |
| **Todas las escalas** (con 0 h) | 268 (3) | **6,7 h** (4,5–9,7) | 36 % | 22 % | 14 % |

De la espera sin terminar más larga no se sabe la terminal: por eso las tres terminales suman 190.

- **¿Qué cambia frente a la media «ingenua»?** Hoy, poco. Con las mismas escalas, la mediana pasa de 12,0 a
  12,2 h y la media, de 27,8 a 29,0 h (medida hasta 240 h). Solo hay 3 esperas sin terminar. Será más útil
  en el corte de febrero o si ese día hay cola. La media que da hoy el cuadro (solo escalas OK) es 28,4 h.
- **Si se usan criterios más amplios, la espera sube.** Con los buques que se van, las dudosas y las de más
  de 10 días, la mediana llega a 15,4 h y la media a 35,8 h.
- **Se fueron sin atracar: 6** (5 habían esperado 1 h o más).
- **Pérdida de señal a mitad de espera:** no se han separado estos casos; quedan entre las dudosas.
- ***Log-rank*** (¿la diferencia entre terminales puede ser casualidad?): no parece (p < 0,001). CSP se
  distingue de las otras dos; MSC y APM, entre sí, no (p = 0,22). Con la terminal del portal, las medianas
  son 5,5 h (MSC), 15,4 h (CSP) y 10,5 h (APM), con p = 0,014.
- **Frente a la Autoridad Portuaria** (≈ 44,8 h de media de fondeo, 1.er semestre de 2026): nuestra media en
  los fondeaderos oficiales es 48,3 h (87 escalas). **No es una comparación directa:** otro semestre y otra
  forma de medir.
- **Bibliografía:** Kaplan y Meier (1958), DOI comprobado. No he encontrado ningún artículo revisado que
  use este método con portacontenedores en fondeo. Lo más parecido es un documento de trabajo con un
  modelo de Cox sobre retrasos por mal tiempo en puerto (Enerstvedt, 2025), del que solo he leído el
  resumen.

---

## Tarea 6. Límites de la terminal APM

Atraques a menos de 50 m del borde del recinto de APM (484 atraques desde el 29/10):

| Buque | Atraque (UTC) | Terminal asignada | Distancia | Comentario |
|---|---|---|---|---|
| ECO ZEPHYR (148 m) | 05/11 05:13 | CSP | 11 m | Cambió de muelle, de CSP a APM, en la misma escala: la posición guardada mezcla los dos |
| ECO PONENTE (148 m) | 21/11 12:37 | APM | 32 m, dentro | Correcta |
| AS NINA (228 m) | 13/11 15:55 | APM | 44 m, dentro | Correcta |

- En los vecinos: MSC NIOVI VIII (05/12 16:38), asignado a MSC, a 48 m del recinto de CSP.
- **Plano oficial posterior a junio de 2025: no encontrado.** Los últimos planos localizados en la web de la
  Autoridad Portuaria son de 2018 y 2020. Su ficha de APM
  (https://www.valenciaport.com/en/servicio/apm-terminals-valencia-tcv/, 08/05/2024) indica los muelles de Levante
  (1.230 m) y Llovera (430 m). La noticia de APM de junio de 2025 habla de grúas y de un segundo atraque
  para megabuques en el muelle de Levante, no de terreno nuevo.
- El recinto de APM no se ha tocado, y no hay motivo para hacerlo.

---

## Fuentes

Datos AIS: aisstream.io; Open Waters AIS (contiene información de la base de datos de voluntarios de Open
Waters AIS, disponible bajo licencia ODbL 1.0); AISHub contributors (www.aishub.net); OpenSeaFeed
(CC BY 4.0). Cifras de Open Waters, solo agregadas. Escalas oficiales: ValenciaportPCS, consulta pública del
16/12/2026, usada solo para comprobar.
