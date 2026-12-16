# Método de análisis (módulos 7c)

Documento de trabajo para el capítulo de metodología del TFG. Cada módulo se
propone aquí **antes** de programarlo; el código solo se escribe cuando el método
está aprobado. Las marcas **[VERIFICAR]** señalan lo que aún no se ha podido
confirmar en la fuente original, con indicación de dónde comprobarlo.

| Módulo | Versión del método | Estado |
|---|---|---|
| 7c.1 Precisión de la ETA declarada | `eta-v1` | **Aprobado por el tutor el 02/12/2026**, con la condición de documentarlo (D-20; ver «Justificación de cada regla»); desplegado el 15/11/2026 |
| Esperas sin terminar (Kaplan-Meier) | `supervivencia-v1` | **Propuesta (16/12/2026)**, sin programar; ver el apartado al final |
| 7c.2 Combustible, CO₂ y coste EU ETS de la espera | `emisiones-v1` | **Propuesto y decidido por Marcos el 13/12/2026** (sin programar; ver apartado al final) |
| 7c.3 Escenarios de llegada *just in time* | `jit-v1` | Pendiente |
| Escalas: unir las esperas partidas | `escalas-v3` | **Congelado el 15/11/2026 (D-22)**: programado y desplegado; desde ahora solo se corrigen errores |
| Escalas: completar con la zona de aproximación | `escalas-v2` | **Aprobado y desplegado (11/11/2026, D-19)** |

---

## Escalas: unir las esperas partidas (`escalas-v3`, congelado el 15/11/2026)

> **Método congelado (D-22, 15/11/2026).** A partir de ahora solo se corrigen errores; no se cambian
> reglas. Reglas definitivas:
> - **Espera con histéresis:** empieza en el área de espera con < 1 kn o estado «fondeado» (a
>   < 3,9 kn); continúa mientras el buque siga en el área a < 3,9 kn.
> - **Área de espera:** 25 NM desde la bocana (39,44 N; 0,31 W), fuera del recinto, sin 3 NM
>   alrededor de Sagunto. La espera sigue viva mientras el buque esté en el área.
> - **Unión** de una escala «sin atraque» con la siguiente del mismo buque si empieza en menos de
>   72 h y no hay indicios de otro puerto.
> - **Mínimo de 1 h** para contar una espera, con ≥ 3 h como sensibilidad. **Sensibilidad del
>   umbral:** reglas de 1,0 kn y de 3,9 kn.
> - **Dos esperas:** «en fondeadero oficial» (Resolución APV 2020, medible desde el 29/10) y «total
>   en el área de espera» (desde el 08/11 a las 17:05).
> - **Merodeo lento:** horas en el área a 1–3,9 kn antes de llegar (como mucho 72 h), descriptivo;
>   no se suma a la espera.
> - Parámetros en `subzones.geojson` (`method`), código en `collector/escalas_v3.py`. Los apartados
>   siguientes cuentan cómo se llegó a estas reglas.

### 1. Problema
- La revisión manual de los 9 casos de ETA con error de más de 24 h
  (`informes/revision_eta_24h_fichas_2026-11-15.md`) mostró que `escalas-v2` **parte en dos una
  misma espera** cuando el buque no se queda quieto.
- `escalas-v2` da por terminada una espera («se fue sin atracar») si el buque pasa más de 12 h
  sin una posición por debajo de 1 nudo. Muchos portacontenedores **merodean** a 1–8 nudos por la
  zona durante horas o se alejan a esperar más lejos.
- Resultado: la primera parte sale «EXCLUIDA: sin atraque» y la segunda, con una espera muy
  corta. Ejemplos: MSC ANZIO II, 0 h en lugar de 43 h; EVER GIFTED, 0,4 h en lugar de 77 h.
  **Las esperas salen más cortas de lo real.**

### 2. Cambios propuestos (todo lo demás, igual que `escalas-v2`)

**(a) Umbral de espera calibrado y espera viva mientras el buque esté en el área.**
- Fuera del recinto, un buque está «esperando» si va a menos de **V\* = 3,9 kn** y está **dentro
  del área de espera**. Fuera del área, ir despacio no cuenta como espera en València.
- La espera solo se da por terminada si el buque pasa **más de 12 h fuera del área de espera**,
  aunque dentro se mueva más deprisa que V\*. Mientras siga en el área, la espera sigue viva.
- El fin de la espera sigue siendo el momento en que el buque arranca definitivamente hacia el
  puerto (D-15).

**Cómo se ha calibrado V\* (método de Ma et al., 2023).** Ma et al. calculan la distribución de
la velocidad de los buques fuera del puerto. Esa distribución tiene dos picos: los que esperan,
cerca de 0 kn, y los que navegan. El umbral es el **punto de silla** entre los dos picos (en
Qingdao, 2,45 kn para portacontenedores). Con nuestros datos (15/11/2026, solo lectura):
- 127 portacontenedores con atraque en MSC, CSP o APM; posiciones fuera del recinto a menos de
  30 NM, de las dos zonas.
- Cada posición se **pondera por el tiempo que representa** (hasta la siguiente, como mucho
  60 min). Así se corrige que se guarden más posiciones de los buques en marcha que de los parados.
  Es una adaptación nuestra al muestreo, no un paso del artículo.
- Con la velocidad declarada (SOG): pico de espera en 0–0,25 kn (61 % del tiempo), pico de
  navegación en 11 kn y **punto de silla en 3,75–4,00 kn**, es decir, **3,9 kn**.
- Con la velocidad media entre posiciones (la variante del artículo), el tramo de 3 a 9 kn es
  casi plano y el mínimo cae en 8,4 kn, sin una silla clara. Por eso se usa la SOG.
- **Cautela:** entre 3 y 9 kn la distribución es casi plana; la silla existe, pero es poco marcada.

**Sensibilidad al umbral (ensayo del 15/11/2026).**

| V\* | Esperan ≥ 1 h | Mediana | Media | P90 |
|---|---|---|---|---|
| 1,0 kn (el de `escalas-v2`, con las reglas (a) y (b)) | 57,7 % | 2,7 h | 12,4 h | 36,7 h |
| 2,45 kn (el valor de Ma et al. para Qingdao) | 68,0 % | 5,5 h | 14,0 h | 41,0 h |
| **3,9 kn (calibrado con nuestros datos)** | **68,0 %** | **5,6 h** | **14,3 h** | **43,0 h** |

*Escalas OK de portacontenedores iniciadas desde el 08/11 a las 17:05 (opción A).* Entre 2,45 y
3,9 kn casi no cambia nada. El salto está entre 1 y 2,45 kn: con un umbral más alto, la espera
empieza cuando el buque reduce por debajo de esa velocidad al llegar, no cuando se queda casi
quieto. **Hay que decidir qué se considera «empezar a esperar».**

**Área de espera (hasta dónde llega).**
- Mar a menos de **25 NM de la bocana del puerto** (39,44 N; 0,31 W), fuera del recinto portuario,
  quitando un círculo de **3 NM alrededor del puerto de Sagunto** (está a 12,7 NM).
- **Por qué 25 NM:** el 99 % del tiempo que los portacontenedores pasan por debajo de V\* en las
  96 h anteriores a atracar ocurre a menos de 25 NM (el 97 %, a menos de 20 NM; mediana, 3,8 NM).
  25 NM deja fuera los puertos de Gandía (27,7 NM), Castellón (35,1 NM) y Dénia (40,8 NM). No se
  registró ningún tiempo de espera a menos de 3 NM de ellos ni de Sagunto.
- Sustituye al «área de espera ampliada» de `escalas-v2` (39,25–39,60 N; 0,36 W–0,25 E), que no
  llegaba a los buques que esperan al sur o algo más lejos, como TRADEWIND a 25–31 NM al SE.

**(b) Unir una escala «sin atraque» con la siguiente del mismo buque.**
- Si una escala acaba sin atraque y la siguiente del mismo buque empieza **en menos de 72 h**, se
  unen en una sola, **salvo que haya indicios de escala en otro puerto** entre medias:
  - un destino declarado de otro puerto (`voyage_data`, con las mismas reglas de destino que
    `eta-v1`); o
  - posiciones de la zona de aproximación con el buque parado (< 0,5 kn) y el estado AIS
    «fondeado» o «amarrado» fuera del área de espera.
- La escala unida conserva la llegada de la primera parte y el atraque de la segunda. El hueco
  entre las dos no cuenta como «buque sin señal», porque se sabe que estaba fuera del área. Se
  anota cuántas horas duró el hueco (`joined_gap_h`).

### 3. Ensayo de `escalas-v2` frente a `escalas-v3` (15/11/2026, solo lectura)
Datos del 29/10 a las 19:18 al 15/11 a las 19:35 UTC; V\* = 3,9 kn; área de 25 NM.

**Qué cambia.**
- Escalas: 203 con v2 y 197 con v3. Escalas «sin atraque»: de 12 a 6. **3 uniones** (entre ellas
  TRADEWIND y MIMMI SCHULTE) y **ninguna rechazada** por indicios de otro puerto. Las demás esperas
  partidas (MSC ANZIO II, EVER GIFTED, CMA CGM HARMONY, PAOLO…) ya se arreglan con la regla (a).
- De las 152 escalas con atraque en contenedores, cambia la espera en 118. La mayoría cambia
  poco: unos minutos más al empezar la espera al bajar de 3,9 kn. Cambia la calidad en 9, todas de
  OK a DUDOSA.
- **Por qué esas 9 pasan a DUDOSA:** la espera empieza ahora antes, más lejos o con menos
  posiciones, y aparecen «llegada no observada» o «buque sin señal». Algunas suben mucho
  (MSC JASPER VIII de 0,6 a 26,3 h, con un hueco de 11 h; OOCL HONG KONG de 0 a 9,5 h, con un hueco
  de 6 h). Al ser dudosas no entran en las estadísticas, pero conviene revisarlas a mano.

**Mayores cambios de espera (v2 → v3):** TRADEWIND 37,5 → 201 h (unida); EVER GIFTED 0,4 → 77 h;
PAOLO 6,4 → 68,7 h; MSC ANZIO II 0 → 43 h; MIMMI SCHULTE 18,8 → 56,7 h (unida); CMA CGM HARMONY
18,8 → 55,2 h.

**Estadísticas de espera** (escalas OK de portacontenedores iniciadas desde el 08/11 a las 17:05):

| Grupo | n (v2 / v3) | Esperan ≥ 1 h (v2 / v3) | Mediana (v2 / v3) | Media (v2 / v3) | P90 (v2 / v3) |
|---|---|---|---|---|---|
| **Total** | 28 / 25 | 53,6 % / **68,0 %** | 2,1 / **5,6 h** | 8,6 / **14,3 h** | 21,2 / **43,0 h** |
| MSC | 16 / 15 | 62,5 % / 73,3 % | 4,1 / 8,5 h | 11,1 / 15,6 h | 36,7 / 43,0 h |
| CSP | 4 / 4 | 75 % / 100 % | 4,2 / 21,4 h | 12,2 / 28,2 h | 40,1 / 68,7 h |
| APM | 8 / 6 | 25 % / 33 % | 0,0 / 0,3 h | 1,9 / 1,6 h | 3,3 / 3,5 h |
| < 150 m | 5 / 4 | 40 % / 50 % | 0,0 / 4,3 h | 5,0 / 7,1 h | 19,7 / 19,8 h |
| 150–200 m | 5 / 5 | 20 % / 80 % | 0,0 / 9,3 h | 13,0 / 23,7 h | 64,5 / 64,6 h |
| 200–300 m | 11 / 10 | 64 % / 60 % | 5,1 / 4,8 h | 8,8 / 15,0 h | 21,2 / 37,3 h |
| ≥ 300 m | 7 / 6 | 71 % / 83 % | 2,3 / 5,0 h | 7,8 / 10,1 h | 7,1 / 7,1 h |

- Media entre los que esperan ≥ 1 h: 16,1 h con v2 y **20,9 h con v3**.
- Añadiendo las escalas en curso que ya han atracado (su espera está cerrada): n = 34, el 70,6 %
  espera ≥ 1 h, y la media entre los que esperan es de 22,5 h.
- **Cautela:** son 25 escalas de una semana, con grupos de 4 a 15. Además, las esperas más largas
  todavía no han terminado (TRADEWIND 201 h, EVER GIFTED 77 h y CMA CGM HARMONY 55 h siguen «en
  curso»), así que las cifras están **sesgadas hacia esperas cortas**.

**Los 9 casos revisados con `escalas-v3`.**

| Buque | `escalas-v2` | `escalas-v3` |
|---|---|---|
| TRADEWIND | 135,8 h (excluida) + 37,5 h | **201,0 h, una sola escala** (unida; hueco de 25 h) |
| EVER GIFTED | 47,0 h (excluida) + 0,4 h | **77,0 h, una sola** |
| MSC ANZIO II | 31,6 h (excluida) + 0 h | **43,0 h, una sola** |
| CMA CGM HARMONY | 19,9 h (excluida) + 18,8 h | **55,2 h, una sola** |
| MSC YUXIN | 64,5 h + reatraque con 0 h | 64,6 h + reatraque con 9,3 h (son dos estancias distintas: está bien que sigan separadas) |
| WEC CORNEILLE | 17,3 h + 24,9 h | 20,7 h + 25,0 h (dos estancias, separadas) |
| TROUPER | sin cambios (escalas distintas, con Barcelona entre medias) | sin cambios |
| MSC FEBE, ONE MANEUVER | 48,6 h y 29,7 h | 52,0 h y 30,1 h |

### 4. Comparación con la referencia oficial de la APV (1.er semestre de 2026)
Fuente: Autoridad Portuaria de Valencia, «Tiempos medios de escala» (consultado el 15/11/2026;
`md/notas/2026-11-15_APV_tiempos_escala_1S2026.md`).

| Indicador | APV, 1.er semestre de 2026 | AIS `escalas-v3`, 08–15/11/2026 |
|---|---|---|
| Escalas de portacontenedores | 1.347 | 25 (OK) |
| % que fondea (APV) / que espera ≥ 1 h (AIS) | 37,8 % | 68,0 % |
| Espera media de los que fondean (APV) / esperan (AIS) | ≈ 44,8 h | 20,9 h |
| Buques pequeños (APV: < 2.000 TEU; AIS: < 200 m) | fondean el 63–72 % | esperan ≥ 1 h el 67 % (6 de 9) |
| Buques grandes (APV: ≥ 10.000 TEU; AIS: ≥ 300 m) | fondean el 8–12 % | esperan ≥ 1 h el 83 % (5 de 6) |

**No son la misma medida, y no se pueden comparar directamente:**
1. **Dónde se espera.** La fase «entrada en aguas portuarias» de la APV empieza al entrar en la
   Zona II, y solo «con fondeo» incluye la espera en el fondeadero. **Los buques que esperan a la
   deriva fuera de la Zona II** (al este de 0° 12,714′ W, como la mayoría de los casos revisados) no
   aparecen en esa fase [VERIFICAR en la metodología de la APV, T10]. El AIS sí cuenta esa espera.
   Esto podría explicar por qué los buques grandes «fondean» poco según la APV pero esperan
   según el AIS.
2. **Qué es «esperar».** Para la APV es fondear; para nosotros, estar por debajo de V\* en el área de
   espera, contando también la reducción de velocidad al llegar. Con «≥ 1 h» se quitan las
   maniobras cortas, pero no todas.
3. **Periodo y tamaño de la muestra:** un semestre frente a una semana; meses distintos.
4. **Censura:** la APV mide escalas terminadas; las nuestras más largas aún no han acabado. Por eso
   nuestra media sale más baja, y por eso conviene un análisis de supervivencia (Kaplan-Meier).
5. **Tamaño del buque:** la APV clasifica por TEU y nosotros por eslora. La correspondencia es
   aproximada [VERIFICAR]. Además, nuestro filtro de 100 m o más deja fuera parte de los «Small
   Feeder».

**Conclusión del contraste:** las cifras no contradicen a la APV, porque miden cosas distintas.
Para la memoria convendría presentar dos esperas: «en el fondeadero», comparable con la APV, y
«total en el área de espera», la que interesa para el JIT y las emisiones.

### 6. Primeros resultados en el servidor (15/11/2026 a las 20:03 UTC, PROVISIONALES)
Escalas OK de portacontenedores. Espera total: escalas iniciadas desde el 08/11 a las 17:05 (n = 27).
Fondeadero oficial: desde el 29/10 (n = 107).

| Grupo | Esperan ≥ 1 h | ≥ 3 h | Mediana | Media | P90 | Fondean (oficial) | Media en fondeadero |
|---|---|---|---|---|---|---|---|
| **Todas** | **59,3 %** | 55,6 % | **3,4 h** | 12,7 h | 41,1 h | **31,8 %** | **51,0 h** |
| MSC | 70,6 % | 70,6 % | 5,5 h | 13,4 h | 39,2 h | 21,7 % | 33,1 h |
| CSP | 75,0 % | 50,0 % | 21,1 h | 27,7 h | 60,0 h | 62,5 % | 59,2 h |
| APM | 16,7 % | 16,7 % | 0 h | 0,6 h | 1,7 h | 13,8 % | 54,3 h |
| < 150 m | 50 % | 50 % | 2,8 h | 6,3 h | 15,4 h | 52,6 % | 49,2 h |
| 150–200 m | 40 % | 40 % | 0 h | 21,5 h | 55,8 h | 50,0 % | 69,0 h |
| 200–300 m | 60 % | 60 % | 4,5 h | 14,8 h | 40,0 h | 27,0 % | 36,8 h |
| ≥ 300 m | 75 % | 62,5 % | 3,7 h | 7,7 h | 16,6 h | 10,3 % | 37,7 h |

- **Sensibilidad:** con 1,0 kn, 59,3 % esperan ≥ 1 h y la mediana es 3,1 h; con 3,9 kn, 69,2 % y 5,9 h.
- **APV (1.er semestre de 2026):** fondea el 37,8 %, con ≈ 44,8 h de media; buques grandes, 8–12 %;
  feeders, 63–72 %. El AIS en fondeadero oficial (31,8 %, 51,0 h; ≥ 300 m: 10,3 %; < 150 m: 52,6 %)
  sigue el mismo patrón.
- **Merodeo lento:** el 14,8 % de las escalas lo tiene (≥ 1 h), con 5,3 h de media (p. ej., ZIM XIAMEN
  5,6 h; MSC JASPER VIII 6,1 h).

### 5. Decisiones (15/11/2026, D-21)
**Aprobado por Marcos (sin programar todavía):**
- Mantener viva la espera mientras el buque esté en el área de espera (regla a).
- Unir las esperas partidas: una escala «sin atraque» con la siguiente del mismo buque si empieza
  en menos de 72 h y no hay indicios de otro puerto entre medias (regla b).
- **Área de espera de 25 NM** (sin Sagunto).
- **Desdoblar la espera:**
  - **en fondeadero:** tiempo dentro de los fondeaderos oficiales de la Resolución de la APV de
    10/11/2020 (BOE-A-2020-15569). Fondeo norte: 39° 26,170′–27,251′ N; 0° 12,714′–14,804′ W. Fondeo
    sur: 39° 23,000′–24,297′ N; 0° 12,714′–17,029′ W. Comparable con la APV y medible desde el 29/10,
    porque los dos fondeaderos están dentro del rectángulo VALENCIA;
  - **total en el área de espera**, para el JIT y las emisiones.

**Pendiente: el umbral de espera.** Marcos no lo da por bueno: con 3,9 kn «esperan» 5 de 6 buques
grandes, frente al 8–12 % que fondea según la APV, y sospecha que se cuenta la frenada de llegada.
Ensayo de una regla con **histéresis** (15/11/2026, solo lectura; detalle en
`informes/umbral_espera_ensayo_2026-11-15.md`): la espera **empieza** con < 1 kn o «fondeado» y
**continúa** mientras el buque esté en el área a < 3,9 kn.

| Regla | Esperan ≥ 1 h | ≥ 3 h | Mediana | Media | P90 |
|---|---|---|---|---|---|
| 1,0 kn | 59,3 % | 51,9 % | 3,1 h | 11,9 h | 36,7 h |
| 3,9 kn | 69,2 % | 61,5 % | 5,9 h | 14,0 h | 40,1 h |
| **Histéresis** | **59,3 %** | **55,6 %** | **3,4 h** | **12,7 h** | **40,1 h** |

*Escalas OK de portacontenedores iniciadas desde el 08/11 a las 17:05; n = 26–27.*
- **Espera en fondeadero oficial** (histéresis, todo el periodo desde el 29/10, n = 107): fondea el
  **31,8 %**, con una media de **51,0 h**, frente al **37,8 % y ≈ 44,8 h** de la APV. Ningún buque de
  300 m o más entra en un fondeadero oficial (0 de 8; APV: 8–12 % en ULCS y VLCS).
- **Los buques grandes sí esperan, pero a la deriva a 5–22 NM al este**, fuera de la Zona II. La frenada
  de llegada que cuenta la regla de 3,9 kn existe, pero pesa poco (0,3–0,7 h por buque). La diferencia
  con la APV se explica por el **lugar**, no por el umbral.
- Con la histéresis, **7 de las 9 escalas que pasaban a DUDOSA vuelven a ser OK**. Las 2 que siguen
  dudosas tienen huecos de señal reales.
- **Lo que la histéresis no cuenta:** el **merodeo lento sin pararse** (1,3–3,8 kn sin bajar de 1 kn),
  como ZIM XIAMEN (5,6 h) o, probablemente, MSC JASPER VIII y MSC NICOLA MASTRO (con huecos largos).
- **Propuesta:** histéresis como regla principal, más un indicador aparte de «merodeo lento sin
  pararse» (espera en movimiento) para el JIT y las emisiones. Se descarta la variante «histéresis +
  merodeo sostenido de 2 h»: recupera ZIM XIAMEN, pero no los casos con huecos, y vuelve dudosas a dos
  escalas.

**Sigue pendiente:** el umbral mínimo de 1 h para contar una espera.

## Escalas: completar los huecos con la zona de aproximación (`escalas-v2`)

### 1. Problema
- `escalas-v1` (D-15) solo lee la zona VALENCIA, cuyo borde este está en 0,00° de
  longitud, a unas 10–15 NM del puerto.
- Muchos portacontenedores **esperan a la deriva justo al este de ese borde**. Mientras
  están fuera, para `escalas-v1` no existen: la escala sale DUDOSA («sin señal» o
  «llegada no observada») o, peor, sale **OK con una espera más corta de la real**,
  porque solo se ve el último tramo dentro del rectángulo.
- Desde el 08/11/2026 a las 17:04 UTC la zona `APROXIMACION` (D-18) sí los ve.

### 2. Cambio propuesto (lo único que cambia)
- A la trayectoria de cada buque de carga se añaden las posiciones de `APROXIMACION`
  que están **fuera del rectángulo VALENCIA y dentro de un «área de espera ampliada»**:
  39,25–39,60 N y 0,36 W–**0,25 E** (el rectángulo VALENCIA con el borde este movido
  unas 12 NM; en total, ≈25 NM al este del puerto).
- Todo lo demás es igual que en `escalas-v1`: la clasificación (atracado, esperando,
  navegando), las reglas de inicio y fin de escala, y los umbrales de calidad (1 h para
  dar la llegada por vista y 2 h para «sin señal»).
- **Por qué un área limitada y no toda la zona de aproximación:** para no contar como
  «espera en València» a un buque parado en Castellón, Ibiza o Barcelona. Los límites
  norte y sur son los de VALENCIA, así que Castellón (39,97 N) queda fuera.
- **Por qué 0,25 E:** en el ensayo, los buques que esperaban fuera estaban entre 0,00 y
  0,17 E, y el resultado fue **idéntico** con el borde en 0,15, 0,25 o 0,50 E. Se elige
  0,25 E para dejar margen sin acercarse a Ibiza.
- **Precisión:** la zona de aproximación guarda al momento el paso de «en marcha» a
  «parado» y al revés. El inicio y el fin de la espera tienen la misma precisión que en
  VALENCIA, siempre que el buque se oiga en ese momento. Si no, la precisión es de hasta
  60 min, el intervalo de un buque parado en esa zona.
- **Transparencia:** cada escala indicará cuántas posiciones vienen de la zona de
  aproximación (columna nueva `puntos_aprox` en la tabla y en el CSV). `escalas-v1` se
  podrá seguir calculando (parámetro `fill_zone: null`) para comparar las dos versiones
  en el TFG.

### 3. Ensayo (11/11/2026, solo lectura, datos hasta las 18:45 UTC)
Se calcularon las escalas con las dos versiones sin guardar nada.

- **Escalas anteriores al 08/11: idénticas** en las dos versiones (no hay datos de
  aproximación con que completarlas).
- **Escalas de portacontenedores con atraque desde el 08/11 17:04: 19, de las que
  cambian 4.**

| Buque | `escalas-v1` | `escalas-v2` | Puntos añadidos |
|---|---|---|---|
| MSC GAYANE | DUDOSA (sin señal 2,5 h), espera 0,5 h | **OK, espera 7,1 h** | 8 |
| MSC ARUSHI R. | OK, espera 0,6 h | **OK, espera 5,1 h** | 6 |
| CMA CGM INNOVATION | OK, espera 1,6 h | **DUDOSA, espera ≥ 31,1 h** (ya esperaba cuando empezó la zona de aproximación y tuvo un hueco de 4 h) | 29 |
| TEXAS TRIUMPH | EN CURSO, sin espera | **EN CURSO, espera 40,1 h** | 41 |

- **Lectura:** de las 12 escalas OK de `escalas-v1` en ese periodo, **2 tenían la espera
  muy subestimada** (0,6 h frente a 5,1 h y 1,6 h frente a 31 h o más). Es un sesgo
  sistemático hacia esperas más cortas, no un error aleatorio.
- La muestra es de solo 3 días: las cifras indican la dirección del sesgo, no su
  tamaño.

**Comprobación caso a caso (posiciones, velocidad y ETA declarada; 11/11/2026).**
- **CMA CGM INNOVATION:** parado (0,1–0,7 kn) entre 0,08 y 0,14 E desde el 08/11 a las
  17:00 hasta el 09/11 a las 19:16; arranca a 11 kn a las 21:01 y atraca el 10/11 a
  la 01:15. El 08/11 a las 21:58 cambió su ETA a «10/11 00:00»: sabía que iba a esperar.
  `v1` solo vio la pausa final junto a la bocana (1,6 h).
- **TEXAS TRIUMPH:** llega a 11,7 kn y se para a 0,04 E el 09/11 a las 18:03 (su ETA
  declarada era las 19:00). Espera a la deriva entrando y saliendo del rectángulo hasta
  el 11/11 a las 10:09 y atraca a las 13:17. `v1` partió esa espera en dos por un hueco
  de 12 h fuera del rectángulo y no le asignó espera.
- **MSC GAYANE:** llega a 13 kn y se queda a 0,5–3 kn junto al borde desde las 02:51
  (ETA declarada: 03:00) hasta las 09:55. `v1` solo vio media hora.
- **MSC ARUSHI R.:** caso ambiguo. Sale del puerto el 10/11 por la mañana, se para
  unas 3 h a 0,07 E y vuelve a atracar a las 17:17. `v2` da 5,1 h porque, como `v1`
  (D-15), cuenta la espera desde la primera parada hasta que arranca definitivamente
  hacia el puerto, con los ≈1,6 h de desplazamiento entre las dos paradas incluidos.
- **Conclusión:** en los cuatro casos `v2` se ajusta a lo que hizo el buque y `v1` no.
  La diferencia no es ruido: `v1` no ve la parte de la espera que ocurre al este de
  0,00°. La ETA declarada coincide con la llegada a la zona de espera, no con el
  atraque, igual que en el diagnóstico del apartado 7c.1 §3.

### 4. Consecuencias para el TFG
- Las esperas calculadas con datos **anteriores al 08/11** probablemente están
  **subestimadas**, y no se pueden corregir, porque esos días no había zona de
  aproximación. Se dirá en la memoria (LIMITACIONES.md).
- Para los resultados finales conviene usar las escalas con atraque **desde el 08/11**,
  calculadas con `escalas-v2`. Hay que decidirlo con el tutor, junto con la fecha de
  corte [pendiente].
- `escalas-v2` también beneficia a 7c.1 (la llegada a la zona de espera se ve mejor) y a
  7c.2 (el tiempo de espera, y con él el combustible y el CO₂, sería mayor).

### 5. Aprobado el 11/11/2026: decisiones tomadas (D-19)
- **Periodo de las esperas (opción A).** Las estadísticas de espera (media, mediana,
  percentiles, histograma) usan solo las escalas que **empiezan desde el 08/11/2026 a
  las 17:05 UTC** (parámetro `wait_stats_from`). Antes de esa hora no había zona de
  aproximación y las esperas pueden estar recortadas. Las escalas anteriores siguen
  sirviendo para contar escalas, medir la estancia en el muelle y analizar la ETA.
- **Definición de espera (se mantiene la de D-15).** Va desde la primera parada fuera
  del recinto hasta que el buque arranca definitivamente hacia el puerto, con los
  desplazamientos cortos entre paradas incluidos (caso de MSC ARUSHI R.): es tiempo
  perdido aunque el buque se mueva un poco.
- **Esperas de menos de 1 h.** En el área ampliada la posición de un buque parado se
  guarda cada 60 min, así que una espera de menos de 1 h no se mide con precisión.
  Fijar un umbral mínimo de 1 h para contar una espera está **pendiente de decidir**
  (no se ha programado). En el ensayo no hubo ninguna escala OK con espera entre 0 y 1 h.
- **Ensayo con el código definitivo (11/11/2026, datos hasta las 19:03 UTC, solo
  lectura):** 11 escalas de portacontenedores empiezan después del corte: 7 OK y 4 en
  curso, ninguna dudosa; 4 usan posiciones de la zona de aproximación. Esperas de las
  7 OK: mediana 7,1 h con `escalas-v2` frente a 3,3 h con `escalas-v1` sobre el mismo
  periodo; entre las 6 que esperaron, media 15,5 h y mediana 13,4 h. **Son solo 7
  escalas en 3 días**: sirven para comprobar el método, no como resultado. Además, las
  escalas que empiezan y terminan en tan pocos días son, por fuerza, las de espera
  corta (las largas siguen en curso), así que estas cifras subirán.

### 6. Qué se ha programado
- `collector/port_calls.py`: leer las posiciones de la zona de relleno y mezclarlas
  según el apartado 2 (unas 40 líneas).
- Parámetros en `subzones.geojson` (`method`): `version: "escalas-v2"`,
  `fill_zone: "APROXIMACION"` y `fill_box_east: 0.25`.
- Columna `puntos_aprox` en `analysis.db`, la API, el CSV y el cuadro de escalas.
- Tests: con `fill_zone: null` el resultado debe ser idéntico a `escalas-v1`, y además
  hay casos como los de MSC GAYANE y un buque parado en Castellón, que no debe contar.
- Columnas nuevas en el resumen: `wait_calls` (escalas usadas para las esperas) y la
  media y la mediana solo entre los buques que esperaron.
- Despliegue con tu «sí»: `git pull`, añadir los parámetros al `subzones.geojson` del
  servidor y reiniciar el Collector (unos segundos, registrado), para que cargue el
  código nuevo.

---

## 7c.1 Precisión de la ETA declarada (`eta-v1`)

### 1. Pregunta

¿Cuánto se equivoca la hora estimada de llegada (**ETA**, *Estimated Time of
Arrival*) que los buques portacontenedores declaran por AIS al venir a València,
y con cuánta antelación es fiable? La respuesta alimenta el escenario C del
módulo 7c.3: un buque solo puede ajustar su velocidad si se sabe con tiempo
cuándo debe llegar.

### 2. Qué es la ETA del AIS (fuente y formato)

- La ETA viaja en el **mensaje AIS 5** (datos estáticos y del viaje), que un buque
  de clase A emite **cada 6 minutos**. Su formato es «MMDDHHMM UTC»: mes, día,
  hora y minuto, **en UTC y sin año** (ITU, 2014, según la transcripción de USCG
  Navigation Center, s. f.).
- **Valores «no disponible»** del estándar: mes 0, día 0, hora 24 o minuto 60
  (ITU, 2014).
- **La escribe la tripulación a mano.** La OMI indica que el destino y la ETA se
  introducen «al inicio del viaje» y se mantienen actualizados «según sea
  necesario» (OMI, 2015, anexo). También recomienda escribir el destino con el
  código UN/LOCODE (València = `ESVLC`) e incluso usar el campo para «puerto de
  salida y siguiente puerto».
- **Se sabe que estos campos manuales tienen errores** (Harati-Mokhtari et al.,
  2007). En 2026 todavía se debatía en la OMI cómo mejorar su fiabilidad (ICS,
  2026) [VERIFICAR autores y fecha del documento MSC 111/19/6].
- **Referencia local:** un estudio con datos del propio Puerto de València midió un
  error absoluto medio de 1066 min (unas 18 h) en la ETA de partida, frente a 13 min
  con un modelo predictivo (Valero et al., 2021) [VERIFICAR en el artículo qué ETA
  de partida usan, la del AIS o la que comunica el consignatario, y en qué tabla
  aparece la cifra].

> **¿Qué es UTC?** Es la hora universal, sin horario de verano. En València, en
> invierno, son las 12:00 locales cuando en UTC son las 11:00. Todo el sistema
> trabaja en UTC.

### 3. Qué datos tenemos realmente (diagnósticos del 04/11 y del 15/11/2026)

**Cómo se guarda la ETA.**
- El Collector guarda en `voyage_data` cada **cambio** de destino, calado o ETA,
  con la hora a la que llegó. Si la ETA no cambia, no se añade fila: sigue
  vigente la anterior.
- El año lo deduce el Collector al recibir el mensaje: elige la primera fecha que
  no quede más de 30 días en el pasado (`collector/messages.py`, función
  `clean_eta`). Por ejemplo, el 30/12 una ETA «01-02» se entiende como 2 de enero
  del año siguiente. Así queda resuelto el cambio de año.

**Diagnóstico del 15/11/2026** (ensayo de solo lectura en el servidor con el código de
`eta-v1`, escalas `escalas-v2`; datos del 29/10 a las 19:18 al 15/11 a las 18:37 UTC):

| Indicador | Valor |
|---|---|
| Filas en `voyage_data`, zona VALENCIA | 1261, de 295 buques (1181 con ETA válida) |
| Filas en `voyage_data`, zona APROXIMACION (desde el 08/11 a las 17:04) | 4403, de 872 buques (3030 con ETA válida) |
| ETA que ya había pasado (más de 1 h) cuando el buque la emitió | 14 % en VALENCIA y 18 % en APROXIMACION |
| Escalas de portacontenedores (MSC, CSP, APM) | 152; 142 con alguna ETA válida antes del atraque |
| ETA en punto (minuto :00) entre los casos utilizables | 62,5 % |

**Casos utilizables por horizonte** (definición `ZONA_ESPERA`, regla de caducidad
aprobada), separando las llegadas anteriores y posteriores a la zona de aproximación:

| Horizonte | Llegadas hasta el 08/11 17:05 (110) | Llegadas desde el 08/11 17:05 (42) | Motivo principal de descarte después |
|---|---|---|---|
| Última ETA | 64 | 24 | ETA caducada (15) |
| 72 h | 0 | 0 | buque no visto (35) |
| 48 h | 0 | 3 | buque no visto (33) |
| 24 h | 1 | 7 | buque no visto (23) |
| 12 h | 1 | 12 | buque no visto (16) |
| 6 h | 3 | 8 | buque no visto (24) |
| 2 h | 7 | 17 | ETA caducada (12) |
| 1 h | 39 | 21 | ETA caducada (14) |
| 0 h | 64 | 24 | ETA caducada (15) |

- La zona de aproximación hace medibles los horizontes de 6 a 48 h, que antes no
  existían. El de 72 h sigue sin casos: a 72 h vista el buque está fuera del
  rectángulo de aproximación o en una zona sin receptores (cobertura «a islas»).
- Con una semana de datos, los horizontes largos tienen muy pocos casos.

**Diagnóstico del 04/11/2026** (histórico; anterior a la zona APROXIMACION y a
`escalas-v2`; consulta de solo lectura, datos del 29/10 al 04/11/2026):

| Indicador | Valor |
|---|---|
| Filas en `voyage_data` (todos los buques) | 451, de 174 buques |
| Filas con ETA válida | 437 (en 14 la ETA venía «no disponible») |
| Filas con hora o minuto «no disponible» (24 / 60) | 0 |
| Buques de carga de 100 m o más con datos | 87 (252 filas; mediana de 3 cambios por buque) |
| ETA que ya había pasado cuando se emitió | 52 de 252 (21 %): ETA sin actualizar tras llegar |
| ETA a más de 30 días vista | 1 |
| Escalas con atraque en terminales de contenedores | 43 (17 OK, 18 dudosas, 8 en curso) |
| … con espera fuera y alguna ETA antes de fondear | 25 de 31 |

**Destinos declarados.** Aparecen `ESVLC`, `VALENCIA`, `ESVLC>ESBCN`,
`ESBCN>ESVLC`, `MAPTM>ESVLC`, `ESVLC-MACAS` y hasta erratas como `ESVLS>MAPTM`.
El signo `>` se usa como «origen > destino». Esto sigue la recomendación de usar el
campo para el puerto de salida y el siguiente (OMI, 2015), aunque el uso del
símbolo `>` es una convención del sector que no aparece en la resolución
[VERIFICAR en SN/Circ.244].

**Tres hallazgos que condicionan el método.**

1. **La ETA declarada se refiere casi siempre a la llegada a la zona de espera, no
   al atraque.**
   - Justo al entrar en espera, la mediana de (ETA − entrada en el fondeadero) es de
     **+0,3 h**, y la mitad de las escalas quedan dentro de ±1 h.
   - Durante la espera, la ETA casi **nunca se actualiza** (0 cambios en 21 de 25
     escalas). Comparada con el atraque, el error es básicamente la duración de la
     espera.
   - Hay excepciones, como MSC LAURA y ONE MANEUVER, cuya ETA coincide con el atraque
     (diferencia de −1,5 h y −0,4 h) y no con el fondeo.
2. **Con la zona de captura actual no se pueden medir los horizontes de 6 a 72 h
   antes de la llegada a la zona de espera.**
   - El rectángulo de captura llega a unas 10–15 millas náuticas del puerto
     (39,25–39,60 N; 0,36 W–0,00), unos 50–70 min de navegación a 13 nudos.
   - Antes de eso, el buque está fuera de cobertura y no recibimos su ETA. De 31
     escalas con espera, a 6 h vista solo había una ETA utilizable; a 1 h vista, 14.
3. **Hay pocas escalas.** Con 6 días de datos, todo resultado es provisional y está
   pensado para recalcularse al acumular semanas.

### 4. Definición de «llegada real»

Se calculan las tres opciones y se recomienda una. Cada una responde a una
pregunta distinta.

| Código | Llegada real | Cómo se obtiene | Qué mide |
|---|---|---|---|
| **`ZONA_ESPERA`** (recomendada) | **Llegada a la zona de espera**: la entrada en espera (fondeadero o deriva) si el buque espera, o la entrada en el recinto portuario si atraca directamente | `t_anchor_in`, o la primera posición dentro de `PUERTO` | Si la ETA acierta **el suceso que la tripulación declara** |
| `RECINTO` | Entrada en el recinto portuario (con práctico, camino del muelle) | Primera posición dentro de `PUERTO` tras la espera | Si la ETA acierta la entrada efectiva en puerto |
| `ATRAQUE` | Hora de atraque | `t_berth` | La distancia entre lo que declara el buque y cuándo puede operar la terminal: es la **brecha de información** que interesa al JIT |

> **Cambio de nombre (11/11/2026).** Esta definición se llamaba `AGUAS` («llegada a
> aguas del puerto»). Se renombra a `ZONA_ESPERA` porque los buques que esperan a la
> deriva al este de 0,00° no están en las aguas del puerto en sentido legal: el límite
> este de la Zona II queda más al oeste, en 0° 12,714′ W (vértice 39° 28,000′ N
> 0° 12,714′ W). **Comprobado el 15/11/2026** en la Resolución de 19 de octubre de 2021
> de la Autoridad Portuaria de Valencia, Pliego de prescripciones particulares del
> servicio de practicaje en el Puerto de Valencia (BOE-A-2021-18011, 04/11/2021),
> prescripción 3.ª. La definición no cambia, solo el nombre.

**Por qué se recomienda `ZONA_ESPERA`:**
- Es el suceso al que se refiere la ETA en la práctica, según el hallazgo 1. Medir
  la ETA contra el atraque mezclaría dos cosas: si el buque estima bien su llegada
  y cuánto le hace esperar el puerto.
- Encaja con la Guía JIT de la OMI. La Guía toma como hito clave la hora solicitada
  de llegada al punto de embarque del práctico (*RTA Pilot Boarding Place*), previa
  al atraque (GloMEEP y GIA, 2020, anexo 1, p. 47).
- El fondeadero y la entrada del recinto son la mejor aproximación de ese punto que
  tenemos. Según el mismo pliego (BOE-A-2021-18011), el punto recomendado de embarque
  de prácticos está «en los alrededores» de **39° 25,188′ N 0° 15,903′ W**. Se anota
  solo como referencia: **no** se usa como definición de llegada, que sigue siendo
  `ZONA_ESPERA`. Todavía no se dibuja en el visor.

**`ATRAQUE`** se calcula y se presenta aparte. No es un error de la ETA, sino la
información que le falta al buque para un JIT. Se conecta directamente con 7c.3.

### 5. ETA vigente en cada horizonte

> **¿Qué es un horizonte?** Es la antelación con la que miramos la ETA. «A 24 h»
> significa «qué ETA declaraba el buque 24 horas antes de llegar».

Para cada escala, cada definición de llegada *T* y cada horizonte
*h* ∈ {72, 48, 24, 12, 6, 2, 1, 0} h:

1. **Momento de referencia:** *t_ref = T − h*. Se añaden los horizontes de 2, 1 y
   0 h porque son los únicos medibles hoy con `ZONA_ESPERA`.
2. **ETA vigente:** la de la última fila de `voyage_data` del buque con hora
   ≤ *t_ref*.
3. **Comprobación de que el buque estaba a la vista:** se exige que haya alguna
   posición o mensaje del buque en [*t_ref − W*, *t_ref*], con *W* = 2 h
   (parámetro).
   - Esto es necesario porque `voyage_data` solo guarda cambios mientras el buque
     está en cobertura. Si no lo vemos, no sabemos si cambió la ETA mientras estaba
     fuera.
   - Se leen las ETA y las posiciones de las **dos zonas** (VALENCIA y
     APROXIMACION): la de aproximación es la que recibe la ETA horas antes de llegar.

**Indicador «última ETA» (añadido el 15/11/2026, D-20).** Además de los horizontes fijos,
para cada escala y definición se toma **la última ETA válida emitida antes de la llegada
real**: se busca hacia atrás desde *T* la fila más reciente que pase los mismos filtros
(destino València, no caducada, no imposible, buque a la vista en las 2 h anteriores a
*T*). Se presenta en la misma tabla, con su **antelación** (cuántas horas antes de llegar
se emitió). Sirve para comparar con Rosa et al. (2026), que comparan la última ETA con la
entrada en la jurisdicción del puerto, y con Chu et al. (2024).

### 6. Error y signo

**e = ETA declarada − llegada real** (en horas)

- **e > 0:** el buque llegó **antes** de lo que declaraba. Ejemplo: ETA 14:00,
  llega 12:30 → e = +1,5 h.
- **e < 0:** llegó **más tarde** de lo declarado. Ejemplo: ETA 14:00, llega 17:00
  → e = −3 h.

> **Criterio (15/11/2026, D-20):** e = ETA − llegada real (positivo = el buque llegó
> antes de lo declarado), el mismo que Rosa et al. (2026) y que el texto de Chu et al.
> (2024). Ojo: la fórmula del sesgo de Chu et al. (2024, ec. 5) usa el signo contrario
> (ATA − ETA); al comparar sesgos con ese artículo hay que invertir el signo.

### 7. Filtros y motivos de descarte

Cada combinación escala × definición × horizonte queda con un estado. Se cuentan
y se publican todos, no solo los utilizables.

| Estado | Regla | Entra en las estadísticas |
|---|---|---|
| `USABLE` | Pasa todos los filtros | Sí |
| `ANTES_CAPTURA` | *t_ref* anterior al inicio de los datos | No |
| `SIN_COBERTURA` | Buque no visto en [*t_ref − W*, *t_ref*] | No |
| `SIN_ETA` | No hay ETA, o es «no disponible» (mes 0, día 0, hora 24, minuto 60) | No |
| `DESTINO_OTRO` | El último puerto del destino declarado no es València | No |
| `DESTINO_DUDOSO` | València aparece, pero no como último puerto (`ESVLC-MACAS`), o el destino está vacío | No; se informa aparte |
| `ETA_CADUCADA` | La ETA ya había pasado más de 1 h **cuando el buque la emitió** (tripulación que no la actualizó). Regla anterior: más de 1 h antes de *t_ref* (ver la nota de abajo) | No; se informa su porcentaje y se calcula una variante que la incluye |
| `ETA_IMPOSIBLE` | ETA a más de 30 días de *t_ref* | No |
| `ESCALA_EXCLUIDA` | Escala `EXCLUIDA` en `escalas-v1` (sin atraque o espera de más de 10 días) | No |
| `LLEGADA_NO_VISTA` | No se observó el suceso de llegada de esa definición (p. ej., el buque apareció ya fondeado) | No |
| `ESCALA_ANTERIOR` *(aprobado y desplegado el 15/11/2026, D-21)* | La ETA se emitió antes de que terminara la escala anterior del mismo buque, o *t_ref* cae antes de ese final: la ETA es de la escala anterior | No |

> **Regla de caducidad: decisión de Marcos del 15/11/2026, confirmada por el tutor el 16/12/2026 (D-20).**
> - **Regla principal, «emisión»** (`caducada_referencia: "emision"`): una ETA es caducada
>   solo si ya había pasado más de 1 h cuando el buque la emitió. Así se quitan las ETA
>   olvidadas (de un viaje anterior) sin quitar los retrasos. Un buque que llega 3 h tarde
>   sin actualizar la ETA cuenta, con un error de −3 h. Es lo comparable con Rosa et al.
>   (2026) y Chu et al. (2024), que no excluyen los retrasos.
> - **Análisis de sensibilidad, «t_ref»** (la regla aprobada el 04/11,
>   `sensibilidad_caducada_referencia: "t_ref"`): caducada si la ETA ya había pasado más de
>   1 h en el momento de mirar (*t_ref*). Excluye a los buques que llegan con más de 1 h de
>   retraso en los horizontes de 0–1 h, y con `ATRAQUE` deja el 82–85 % de los casos fuera.
>   Se calcula siempre y se muestra al lado en el cuadro de mando.
> - **Efecto medido (ensayo del 15/11/2026):** cambia 901 de 4104 casos. Última ETA
>   (`ZONA_ESPERA`, total): 110 casos, mediana −0,05 h y 57 % en ±1 h con «emisión»,
>   frente a 88 casos, mediana +0,1 h y 72 % en ±1 h con «t_ref».
> - **Revisión manual:** los casos con error de más de 24 h (`revision_umbral_h`) se
>   listan para revisarlos a mano (¿retraso real o ETA olvidada que la regla de
>   «emisión» no detecta?). Si hay un patrón, se añadirá una regla concreta.

**Reglas del destino.**
- Se pasa a mayúsculas y se trocea por `>`, `=>`, `->`, `>>` y `-`. Se toma el
  **último** trozo.
- Es València si coincide con `ESVLC`, `ES VLC`, `VLC`, `VALENCIA` o `VALENCIA
  PORT`, o si se diferencia de `ESVLC` en una sola letra (`ESVLS`). La lista es un
  parámetro editable.

**Escalas incluidas.**
- Solo las de las terminales de contenedores (MSC, CSP y APM), como en
  `escalas-v1`: el tipo AIS no distingue portacontenedores.
- Las escalas son las de `escalas-v2` (D-19). Se incluyen las escalas OK, las DUDOSAS
  y las EN CURSO cuyo suceso de llegada se haya observado. Para la ETA solo importa haber visto la llegada; una salida
  no vista no afecta. Además se calcula la variante «solo OK».

**Sospecha de hora local.**
- Algunas tripulaciones podrían escribir la hora local en lugar de UTC, lo que daría
  errores de −1 h en invierno o −2 h en verano.
- No se corrige buque a buque. Se revisará si el reparto de errores tiene picos en
  esos valores y, si los hay, se señalará como resultado a revisar.

### 8. Indicadores

Por horizonte, por definición de llegada y por terminal (y en total):

**Cifras principales** (decisión del 15/11/2026, D-20): la **mediana** y el **% dentro de
±0,5, ±1, ±2 y ±6 h**, como Rosa et al. (2026). El sesgo, el MAE y el RMSE se dan en
segundo plano, porque unos pocos errores muy grandes los mueven mucho.

| Indicador | Fórmula | Explicación sencilla |
|---|---|---|
| *n* | número de casos `USABLE` | Cuántas escalas sostienen la cifra. Con *n* < 5 se muestra «pocos datos» |
| Error medio (sesgo) | (1/*n*) Σ eᵢ | Si los buques tienden a llegar antes (+) o después (−). Errores de signo contrario se compensan |
| Mediana del error | valor central de los eᵢ ordenados | El caso «típico»; un buque con un error enorme no la mueve |
| Error absoluto medio (MAE) | (1/*n*) Σ \|eᵢ\| | Cuánto se equivoca de media, sin importar el signo. Ejemplo: errores de +2 y −2 h dan un error medio de 0 pero un MAE de 2 h |
| Raíz del error cuadrático medio (RMSE) | √((1/*n*) Σ eᵢ²) | Como el MAE, pero castiga más los errores grandes. Lo usan Chu et al. (2024). Añadido el 15/11/2026 (D-20) |
| % dentro de ±0,5, ±1, ±2 y ±6 h | casos con \|eᵢ\| ≤ *k* / *n* | Qué parte de las ETA sería útil para planificar con esa tolerancia. ±0,5 h es el criterio de puntualidad de Rosa et al. (2026) y Michaelides et al. (2019); ±1 h, el de Chu et al. (2024) |
| Percentiles 10 y 90 | valores que dejan por debajo el 10 % y el 90 % de los errores | El rango donde cae el 80 % central de los casos. Ejemplo: P10 = −3 h y P90 = +1 h |
| Intervalo de confianza al 90 % de la mediana (si *n* ≥ 10) | *bootstrap* con 2000 remuestreos | Cuánto podría cambiar la mediana con otras escalas parecidas: una forma de medir la incertidumbre por tener pocos datos |
| % de ETA caducadas | casos `ETA_CADUCADA` / casos con ETA | Cuántas tripulaciones no actualizan la ETA |
| % de ETA en punto (minuto 00) | — | Precisión con la que se declara: si casi todas acaban en :00, la ETA se redondea a la hora |
| Antelación mediana (solo «última ETA») | mediana de *T* − hora de emisión | Con cuánto tiempo se emitió la última ETA válida |

**Categoría «ETA de atraque»** *(aprobada y desplegada el 15/11/2026, D-21; contada, no
descartada)*. En las escalas con al menos 3 h de espera, un caso utilizable de `ZONA_ESPERA` se
marca como «ETA de atraque» si la ETA está más cerca del atraque que de la llegada a la zona de
espera. Entra en las estadísticas igual que los demás, y se informa de qué porcentaje de buques
declara la hora de atraque en lugar de la de llegada (como MSC FEBE y ONE MANEUVER).

**Ensayo de las dos reglas (15/11/2026, solo lectura, sobre `escalas-v3`):**
- 32 casos utilizables pasan a `ESCALA_ANTERIOR` (MSC YUXIN, TROUPER, WEC CORNEILLE…).
- «ETA de atraque»: 6 de 69 escalas con espera de 3 h o más (9 %): ANTIBES EXPRESS,
  MSC CATHERINE VI, MSC FEBE, NICARAGUA EXPRESS, ONE MANEUVER y ZIM VIRGINIA.
- Última ETA (`ZONA_ESPERA`, total): n = 99, mediana +0,4 h, 40 % en ±0,5 h, **66 % en ±1 h**,
  84 % en ±2 h, 94 % en ±6 h; MAE 2,2 h. Antes (v2, sin las reglas): n = 110, mediana −0,1 h, 57 % en
  ±1 h, MAE 5,7 h.
- De los 9 casos de más de 24 h solo quedan **MSC FEBE (+46,8 h) y ONE MANEUVER (+30,6 h)**, las dos
  «ETA de atraque». Las otras 7 ETA aciertan la llegada real con un error de −0,9 a +1,5 h.
- Los horizontes largos se quedan con muy pocos casos (24 h: 3; 48 h: 1; 72 h: 0), porque los
  casos que había eran casi todos de la escala anterior. Hacen falta semanas de datos.

> **Por qué no basta la media (Rosa et al., 2026):** los errores son asimétricos (pocos
> retrasos muy grandes), así que la media puede engañar. Por eso se dan también la
> mediana y los porcentajes dentro de cada banda.

> **¿Qué es un percentil?** Ordenamos los errores de menor a mayor. El percentil
> 90 es el valor que deja por debajo al 90 % de ellos. Para la mediana y los
> percentiles se usa el mismo cálculo que en el resto del cuadro de mando,
> equivalente a PERCENTIL.INC de Excel.
>
> **¿Qué es un *bootstrap*?** Se repite el cálculo 2000 veces, sacando cada vez las
> escalas «al azar con reemplazo» de las que tenemos. El intervalo es el rango
> donde cae el 90 % de esas medianas. No necesita suponer ninguna forma concreta
> para el reparto de los errores.

### 9. Parámetros (archivo `parametros_7c.json`, sección `eta`)

El archivo vive en `Zones/VALENCIA/parametros_7c.json` del servidor. Si no existe, se copia
el de ejemplo, `config-ejemplo/zones/VALENCIA/parametros_7c.json`, que es el que está en el
repositorio. Al cambiar cualquier parámetro, el cálculo se rehace solo.

Ninguno irá escrito en el código. Cada uno llevará su valor, unidad, motivo o
fuente y fecha.

| Parámetro | Valor propuesto | Unidad | Motivo |
|---|---|---|---|
| `horizontes_h` | 72, 48, 24, 12, 6, 2, 1, 0 | h | Encargo del TFG más los horizontes medibles hoy |
| `definicion_principal` | `ZONA_ESPERA` | — | Apartado 4 |
| `ventana_vista_h` (*W*) | 2 | h | Un buque fondeado se guarda cada 10 min y uno en marcha cada minuto; 2 h deja margen para pequeños huecos de recepción |
| `caducada_tolerancia_h` | 1 | h | Una ETA que ya pasó hace menos de 1 h puede ser simplemente un retraso |
| `eta_max_dias` | 30 | días | La misma ventana que usa el Collector para deducir el año |
| `bandas_h` | **0,5**, 1, 2, 6 | h | ±0,5 h: Rosa et al. (2026) y Michaelides et al. (2019); ±1 h: Chu et al. (2024); ±2 y ±6 h: encargo del TFG (15/11/2026) |
| `min_n` | 5 | escalas | Por debajo no se muestran cifras, solo «pocos datos» |
| `destinos_valencia` | `ESVLC`, `ES VLC`, `VLC`, `VALENCIA`, `VALENCIA PORT` | — | Valores observados y UN/LOCODE |
| `bootstrap_remuestreos` | 2000 | — | Habitual; con tan pocos datos el cálculo es instantáneo (semilla fija: resultado repetible) |
| `ultima_eta` | sí | — | Indicador «última ETA» (15/11/2026) |
| `caducada_referencia` | `emision` | — | Regla principal (decisión de Marcos del 15/11/2026, confirmada por el tutor el 16/12/2026; apartado 7) |
| `sensibilidad_caducada_referencia` | `t_ref` | — | Análisis de sensibilidad: la regla aprobada el 04/11 |
| `revision_umbral_h` | 24 | h | Los casos con error mayor se listan para revisarlos a mano |
| `bootstrap_min_n` | 10 | escalas | Intervalo de confianza de la mediana solo con 10 casos o más |
| `llegada_vista_h` | 1 | h | La entrada en el recinto cuenta como vista si hay una posición fuera menos de 1 h antes |

### Justificación de cada regla

Condición del tutor al aprobar `eta-v1` (02/12/2026): dejar escrito en qué se basa cada regla y por
qué. «Decisión propia» significa que no se ha encontrado una fuente que fije ese valor.

| Regla | Valor | Por qué | Fuente |
|---|---|---|---|
| Punto de llegada | `ZONA_ESPERA`: empieza la espera o, si no espera, entra en el recinto | El capitán declara cuándo llega al puerto, no cuándo le darán muelle. Medir contra el atraque mezclaría el error del buque con la cola del puerto | Rosa et al. (2026): entrada en la jurisdicción del puerto; Chu et al. (2024): llegada a aguas de Hong Kong. El punto exacto (primera espera) es una adaptación propia al AIS |
| Última ETA | Última ETA válida emitida antes de llegar, con su antelación | Es la mejor información que tuvo el puerto y la que da más casos | Rosa et al. (2026) |
| Horizontes | 72, 48, 24, 12, 6, 2, 1 y 0 h antes de llegar | Cuanto antes se conoce la ETA, más sirve para planificar; los cortos son los que mejor se miden con esta cobertura | Medir por tramos de antelación: Chu et al. (2024). Los valores: encargo del TFG y decisión propia (los de 12 h o menos, por la cobertura) |
| Banda de ±0,5 h | % de casos con error de 30 min o menos | Es el criterio de «a tiempo», y permite comparar con Sines | Rosa et al. (2026); Michaelides et al. (2019) |
| % en ±1 h | % de casos con error de 1 h o menos | Permite comparar con Hong Kong; además, muchas ETA se redondean a la hora | Chu et al. (2024). Las bandas de ±2 y ±6 h: encargo del TFG |
| Mediana | Cifra principal | Es el caso típico: unos pocos errores enormes no la mueven | Rosa et al. (2026): los errores son asimétricos y la media engaña |
| MAE (error medio sin signo) | Segundo plano | Dice cuántas horas se falla de media, sin que se compensen adelantos y retrasos | Chu et al. (2024) |
| RMSE (como el MAE, pero castiga más los errores grandes) | Segundo plano | Comparable con otros estudios; se separa del MAE cuando hay casos extremos | Chu et al. (2024) |
| Signo del error | *e* = ETA − llegada real; positivo = llegó antes de lo declarado | Hay que fijarlo para no confundir adelantos con retrasos | Rosa et al. (2026). La fórmula del sesgo de Chu et al. (2024, ec. 5) usa el contrario |
| Caducidad («emisión») | Fuera si la ETA ya había pasado más de 1 h cuando el buque la emitió | Quita las ETA olvidadas de otro viaje sin quitar los retrasos reales | Decisión propia, **confirmada por el tutor el 16/12/2026**. Coherente con Rosa et al. (2026) y Chu et al. (2024), que no excluyen los retrasos. La tolerancia de 1 h es decisión propia: por debajo puede ser un simple retraso |
| Sensibilidad «t_ref» | Se repite el cálculo quitando las ETA pasadas más de 1 h en el momento de mirar | Enseña cuánto cambia el resultado con la regla anterior, que excluye retrasos reales | Decisión propia, confirmada por el tutor el 16/12/2026 |
| `ESCALA_ANTERIOR` | Fuera si la ETA se emitió antes de acabar la escala anterior del mismo buque | Esa ETA era de otra visita: compararla con esta da errores falsos de días | Decisión propia, por la revisión manual del 15/11/2026 (3 de los 9 casos de más de 24 h): `informes/revision_eta_24h_fichas_2026-11-15.md` |
| «ETA de atraque» | Con 3 h o más de espera, se marca si la ETA está más cerca del atraque que de la llegada; se cuenta, no se quita | Algunos buques declaran la hora de muelle. Quitarlos mejoraría el resultado de forma artificial | Decisión propia, por la misma revisión (2 de los 9 casos: MSC FEBE y ONE MANEUVER) |

Referencias completas: al final del documento de 7c.1 y en `02_bibliografia/bibliografia_APA.md`
(n.º 4, 31 y 44). Michaelides et al. (2019) se cita a través de Rosa et al. (2026).

### 10. Resultados y dónde se verán (desplegado el 15/11/2026)

> **Estado de lo programado:** módulo, tabla, API y apartado del cuadro de mando hechos,
> con 10 tests. **No se han hecho todavía:** el gráfico del error por horizonte (mediana y
> banda P10–P90; de momento los valores salen en la tabla) y la capa del punto de
> embarque de prácticos en el visor.

- **Tabla `eta_obs` en `analysis.db`**, recalculable como `port_call`. Tiene una
  fila por escala × definición × horizonte, con estado, ETA, hora de la
  declaración, destino tal cual, error y `method_version = 'eta-v1'`.
- **API:** `GET /api/eta_accuracy?zone=VALENCIA`, en JSON o con `&format=csv`
  (CSV para Excel, con `;` y coma decimal).
- **Cuadro de mando `/escalas`**, con un nuevo apartado:
  - cifras clave: MAE y % dentro de ±1 h en el horizonte medible más largo;
  - el error por horizonte (mediana y banda P10–P90);
  - la tabla de casos y de descartes por motivo;
  - un aviso fijo de que son pocos datos.
- **Código:** un módulo nuevo `collector/eta_accuracy.py`, con sus tests, que solo
  lee `voyage_data`, `position` y `port_call`. **No se toca la captura.**
- `eta_obs` se rehace en el mismo momento que las escalas, dentro del mismo archivo.
  Si el cálculo de la ETA fallara, las escalas se guardan igual y el error queda anotado.
- La API admite `&variante=solo_ok` o `&variante=con_caducadas`. Con `&format=csv`
  descarga los casos, y con `&tabla=indicadores`, `&tabla=sensibilidad` o
  `&tabla=revision`, los indicadores, los de la regla de sensibilidad o la lista de casos
  con error de más de 24 h (con columnas para anotar la revisión).
- `eta_obs` guarda cada caso dos veces, con la regla principal y con la de sensibilidad
  (columna `rule`).

### 11. Cobertura: ampliar la captura con una zona de aproximación (requiere tu permiso)

**El límite.**
- Sin ampliar la captura, para la llegada a la zona de espera (`ZONA_ESPERA`) solo se
  pueden medir horizontes de 0–2 h.
- Los horizontes largos (6–72 h) solo existen hoy frente al atraque (`ATRAQUE`), y
  únicamente para los buques que ya estaban esperando.

**La posible solución.**
- Añadir una segunda zona, **«APROXIMACIÓN»**, mucho más grande pero con muestreo
  grueso, por ejemplo una posición cada 30 min en marcha y cada 60 min parado.
- Cada zona tiene su propio muestreo en su `zone.json`: **no hay que tocar el código
  de captura**, solo su configuración. *Corrección (08/11/2026):* el editor de zonas
  de la Fase 5 no permitía cambiar el muestreo; se ha añadido ese parámetro a la API
  del editor (D-18) para crear la zona con la recarga ordenada de siempre.
- Además, esta zona daría la velocidad de aproximación que necesita 7c.3.

| Opción | Alcance | Horizonte cubierto (a 12,5 kn) | Buques a la vez (estimación) | Almacenamiento (estimación) |
|---|---|---|---|---|
| 0. Sin cambios | 10–15 NM | ≈ 1 h | — | ≈ 0,4 GB/año (actual) |
| A. Aproximación media | ≈ 150 NM (37,0–42,0 N; 3,5 W–2,9 E) | ≈ 12 h | 300–800 | + 0,3–0,9 GB/año |
| B. Mediterráneo occidental | ≈ 300 NM, incluye el Estrecho y Baleares | ≈ 24 h | 1000–2500 | + 1–3 GB/año |

**Cautelas de esta estimación.**
- Las cifras de buques y de almacenamiento son **estimaciones mías**, sin medir.
  Supongo unos 60 bytes por posición y el muestreo de 30/60 min. Lo correcto es
  medirlo antes de decidir, con una prueba de 1 h en tu PC que solo cuente mensajes
  sin guardarlos.
- Los receptores AIS terrestres cubren unas decenas de millas desde la costa. Lejos
  de ella habrá huecos, así que el horizonte real se medirá, no se supondrá.
- Los límites de tamaño de zona o de volumen de las fuentes gratuitas (aisstream y
  OpenSeaFeed) están por confirmar [VERIFICAR en sus condiciones de uso].
- **Los datos no se recuperan hacia atrás:** cada semana sin la zona de
  aproximación es una semana sin horizontes largos.

No haré nada de esto sin tu «sí».

**Elegida: opción A, rectángulo completo (08/11/2026, D-18).** Zona `APROXIMACION`,
37,0–42,0 N; 3,5 W–2,9 E (32 grados²), con 1 posición cada 30 min en marcha y 1 cada
60 min parado, más los eventos (arranca/para y cambio de estado AIS). Todos los cambios
de destino, calado y ETA (mensaje AIS 5) se guardan siempre, como en VALENCIA.

**Desplegada el 08/11/2026 a las 17:04 UTC.** En la primera media hora (17:05–17:35)
guardó 296 posiciones y 269 cambios de destino/calado/ETA (250 con ETA válida), sin
huecos ni errores, y VALENCIA siguió igual (324 posiciones frente a 327 la media hora
anterior). Los primeros horizontes largos de 7c.1 se podrán calcular cuando se acumulen
semanas de datos.

**Cifras medidas** (prueba de 1 h en el PC, domingo 08/11/2026 de 15:28 a 16:28 UTC,
`scripts/prueba_aproximacion.py`; resultado completo en
`informes/prueba_aproximacion_2026-11-08.json`):

| Indicador | aisstream | OpenSeaFeed | Total |
|---|---|---|---|
| Mensajes por hora en el rectángulo | 9.318 | 6.747 | 16.065 |
| … dentro de VALENCIA | 2.249 | 1.486 | 3.735 |
| Buques distintos | 955 | 947 | 967 |
| Mensajes AIS 5 (ETA) por hora | 2.048 | 1.311 | 3.359 |
| Mensajes por minuto | | | mediana 259, pico 826 |

- **Alcance real:** máximo 189 NM; la cobertura va «a islas» (València, Palma,
  Barcelona, Cartagena, Alicante e Ibiza), con muy pocos buques entre 30 y 100 NM
  (tabla en LIMITACIONES.md). Un buque con destino València apareció a 158 NM a
  10,8 kn, unas 15 h antes de llegar.
- **Lo que se guardaría en esa hora:** 1.366 posiciones (la mayoría, la primera de
  cada buque) y 352 cambios de destino/calado/ETA. Ocupación medida: 71,5 bytes por
  fila en SQLite.
- **Almacenamiento:** 1,1 GB/año si cada hora fuera como la primera (caso pesimista,
  medido); **0,45–0,6 GB/año** en régimen normal (*estimación* a partir de las
  posiciones guardadas tras los primeros 10 min).
- **Repetidos de aisstream:** 395 mensajes idénticos repetidos en la hora (159 dentro
  de VALENCIA). No los causa el solape de las dos zonas: en la misma hora el servidor,
  suscrito solo a VALENCIA, contó 2.245 mensajes de aisstream frente a los 2.249 de la
  prueba. No afectan a las posiciones guardadas (la base no admite dos con el mismo
  buque y la misma hora, y el muestreo ignora la copia).
- **Límites de las fuentes:** OpenSeaFeed admite en el nivel libre rectángulos de hasta
  30.000 grados² (su especificación OpenAPI); aisstream publica un máximo de 3
  conexiones por cuenta, pero no límites de tamaño de zona ni de mensajes [VERIFICAR:
  no publicados].

### 12. Limitaciones previstas (se pasarán a LIMITACIONES.md al implementar)

- **Muestra pequeña y de pocos días.** Las cifras son provisionales.
- **Horizontes largos sin medir** si no se amplía la captura (apartado 11).
- **ETA manual.** Puede estar desactualizada, en hora local o referida a otro punto.
  Solo se detectan los casos evidentes.
- **El punto de embarque de prácticos** se aproxima con el fondeadero y el recinto.
- **«Portacontenedores»** se identifica por la terminal donde atraca, no por el
  tipo AIS.
- **ETA del AIS frente a ETA oficial.** La ETA del AIS la teclea la tripulación; los
  estudios de comparación (Rosa et al., 2026; Chu et al., 2024) usan la ETA comunicada
  oficialmente al puerto. Las comparaciones son orientativas.

### Bibliografía (7c.1)

La lista completa, con el estado de comprobación de cada fuente (también las de datos AIS), está en
`02_bibliografia/bibliografia_APA.md`, fuera del repositorio. Si algo no coincide, vale la de allí.

- GloMEEP Project Coordination Unit & Global Industry Alliance for Low Carbon
  Shipping. (2020). *Just in time arrival guide: Barriers and potential
  solutions*. International Maritime Organization.
  https://greenvoyage2050.imo.org/wp-content/uploads/2021/01/GIA-just-in-time-hires.pdf
  [VERIFICAR la autoría exacta en la portadilla]
- Chu, Z., Yan, R., & Wang, S. (2024). Evaluation and prediction of punctuality of
  vessel arrival at port: A case study of Hong Kong. *Maritime Policy & Management,
  51*(6), 1096–1124. https://doi.org/10.1080/03088839.2023.2217168
- Harati-Mokhtari, A., Wall, A., Brooks, P., & Wang, J. (2007). Automatic
  Identification System (AIS): Data reliability and human error implications.
  *The Journal of Navigation, 60*(3), 373–389.
  https://doi.org/10.1017/S0373463307004298
- International Chamber of Shipping. (2026). *Revision of the Revised guidelines
  for the onboard operational use of shipborne automatic identification systems
  (AIS) (resolution A.1106(29))* (MSC 111/19/6). https://www.ics-shipping.org/submission/msc-111-19-6-revision-of-the-revised-guidelines-for-the-onboard-operational-use-of-shipborne-automatic-identification-systems-ais-resolution-a-110629/
  [VERIFICAR autores y fecha]
- International Maritime Organization. (2015). *Revised guidelines for the
  onboard operational use of shipborne automatic identification systems (AIS)*
  (Resolución A.1106(29), adoptada el 2 de diciembre de 2015).
  https://wwwcdn.imo.org/localresources/en/OurWork/Safety/Documents/AIS/Resolution%20A.1106(29).pdf
- International Maritime Organization. (2004). *Guidance on the use of the
  UN/LOCODE in the destination field in AIS messages* (SN/Circ.244).
  https://www.navcen.uscg.gov/sites/default/files/pdf/NAIS/IMO_SN_Circ244_AIS_UNLOCODE.pdf
- International Telecommunication Union. (2026). *Technical characteristics for VHF
  automatic identification system using time division multiple access in the
  maritime mobile service* (Recomendación ITU-R M.1371-6).
  https://www.itu.int/rec/R-REC-M.1371
- Ma, J., Zhou, Y., & Zhu, Z. (2023). Identification and analysis of ship waiting behavior outside
  the port based on AIS data. *Scientific Reports, 13*(1), Artículo 11267.
  https://doi.org/10.1038/s41598-023-38080-2
- Michaelides, M. P., Herodotou, H., Lind, M., & Watson, R. T. (2019). Port-2-port
  communication enhancing short sea shipping performance: The case study of Cyprus
  and the Eastern Mediterranean. *Sustainability, 11*(7), Artículo 1912.
  https://doi.org/10.3390/su11071912 (comprobada el 16/12/2026; sin leer)
- Autoridad Portuaria de Valencia. (2026). *Tiempos medios de escala en el Puerto de Valencia*
  [Panel de datos, 1.er semestre de 2026]. Recuperado el 15 de noviembre de 2026, de
  https://www.valenciaport.com/datos/indices/tiempos-medios-escala-puerto-valencia/
- Resolución de 19 de octubre de 2021, de la Autoridad Portuaria de Valencia, por la que
  se aprueba el Pliego de prescripciones particulares del servicio de practicaje en el
  Puerto de Valencia. *Boletín Oficial del Estado*, 4 de noviembre de 2021
  (BOE-A-2021-18011).
- Rosa, L., Borges, F., Isbaex, C., Vásquez, C. L., & Batista, T. (2026). Ship arrival
  patterns at the port of Sines: A comparative analysis of ETA and ATA. *Case Studies
  on Transport Policy, 23*, Artículo 101705. https://doi.org/10.1016/j.cstp.2026.101705
- U.S. Coast Guard Navigation Center. (s. f.). *AIS Class A ship static and voyage
  related data (Message 5)*. Recuperado el 4 de noviembre de 2026, de
  https://www.navcen.uscg.gov/ais-class-a-static-voyage-message-5
- Valero, C. I., Ivancos Pla, E., Vaño, R., Garro, E., Boronat, F., & Palau, C. E.
  (2021). Design and development of an AIoT architecture for introducing a vessel
  ETA cognitive service in a legacy port management solution. *Sensors, 21*(23),
  8133. https://doi.org/10.3390/s21238133


---

## Combustible, CO₂ y coste EU ETS de la espera (`emisiones-v1`, propuesto el 13/12/2026)

> Decidido por Marcos el 13/12/2026 en el chat del proyecto TFG. **Todas las fuentes comprobadas el 13/12/2026: no quedan [VERIFICAR].** Falta solo la muestra manual de VesselFinder y programarlo. Reglas del EU ETS aprobadas por el tutor el 02/12/2026.
> Sin programar. Explicación didáctica completa en los apuntes del TFG (Docs, «Apuntes del TFG — entender mi trabajo», tema 4).

### Qué se mide
El combustible que queman los motores auxiliares y la caldera durante la **espera total en el área** (`escalas-v3`), con el motor principal apagado. No es el ahorro del JIT (eso es `jit-v1`).

### Fórmula
- Combustible (t) = h × (P_aux × 185 + P_cald × 320) / 10⁶
- CO₂ (t) = combustible × 3,206
- CO₂e (t) = combustible × (3,206 + 0,00005 × 28 + 0,00018 × 265) = combustible × **3,255** (MDO)
  - Factores del MDO/MGO (t de gas por t de combustible): CO₂ 3,206 · CH₄ 0,00005 · N₂O 0,00018; sin metano no quemado (*slip*) para el MDO. Fuente: Reglamento Delegado (UE) 2023/2776, anexo (nueva parte A del anexo I del Reglamento (UE) 2015/757). Comprobado en EUR-Lex el 13/12/2026.
  - Potenciales de calentamiento a 100 años: CH₄ 28 · N₂O 265 (IPCC AR5). Fuente: Reglamento Delegado (UE) 2020/1044, anexo I, al que remite el 2023/2776. Comprobado en EUR-Lex el 13/12/2026.
  - El CH₄ y el N₂O suben el resultado un 1,5 % respecto al CO₂ solo.
- Coste (€) = CO₂e × cobertura × precio EUA

### Parámetros y fuentes (Fourth IMO GHG Study 2020, PDF en `02_bibliografia/pdf/IMO_2021_Fourth_GHG_Study.pdf`)
- Potencias fondeado (tabla 17, «Anchored», portacontenedores), kW auxiliares / caldera:
  0–999 TEU 450/250 · 1.000–1.999 910/340 · 2.000–2.999 910/450 · 3.000–4.999 1.350/480 · 5.000–7.999 1.400/580 ·
  8.000–11.999 1.600/620 · 12.000–14.499 1.800/630 · 14.500–19.999 1.950/630 · ≥ 20.000 1.950/700.
- Consumo específico (tabla 19): auxiliares MDO, 2001+, 185 g/kWh; caldera MDO 320 g/kWh.
- Factor de CO₂ (tabla 21): MDO 3,206 t CO₂/t (HFO 3,114, por si hiciera falta).
- Combustible supuesto: MDO. El Mediterráneo es zona SECA (0,10 % de azufre) desde el 1/5/2025 (OMI, MEPC.361(79); comprobado el 13/12/2026).
- Cobertura: 1,0 si la escala anterior es del EEE; 0,5 si no (guía n.º 1 de la Comisión, apdo. 4.1.1). Puertos de transbordo vecinos (no cuentan como escala): Tánger Med y East Port Said (Reglamento de Ejecución (UE) 2023/2297) y, desde el 10/12/2026, también Abu Qir y Damietta (Reglamento de Ejecución (UE) 2026/2562, publicado el 20/11/2026, en vigor a los 20 días). Si el puerto anterior es uno de ellos (en la fecha de la escala), se mira el anterior a ese. Comprobado en EUR-Lex el 13/12/2026.
- Porcentaje a entregar: 100 % para emisiones de 2026 en adelante (40 % en 2024, 70 % en 2025): art. 3 *ter quinquies* (3gb) de la Directiva 2003/87/CE, introducido por la Directiva (UE) 2023/959. Comprobado en EUR-Lex el 13/12/2026.
- Precio EUA: media de las subastas primarias de EEX en el periodo de datos; sensibilidad con el mínimo y el máximo.

### Decisiones de Marcos (13/12/2026)
1. **Tamaño:** clase de TEU a partir de la eslora del AIS, con la tabla 3.2.1 de Iwasaki y Yamagata (2017), NILIM Technical Note n.º 991 (eslora con cobertura del 50 % y TEU del 25 al 75 % para cada clase de peso muerto; datos de Lloyd's 2017 y Clarkson 2017 de buques en servicio en 2016). Puntos (eslora m → TEU, punto medio del rango): 138 → 600 · 175 → 1.450 · 201 → 2.300 · 228 → 3.150 · 269 → 4.000 · 285 → 4.900 · 338 → 8.300 · 367 → 11.750 · 378 → 13.900 · 400 → 17.250. Interpolación lineal entre puntos; por debajo de 138 m, clase 0–999. Cortes resultantes para las clases de la OMI (cálculo propio, 13/12/2026): < 155 m → 0–999 · 155–192 → 1.000–1.999 · 192–223 → 2.000–2.999 · 223–287 → 3.000–4.999 · 287–333 → 5.000–7.999 · 333–368 → 8.000–11.999 · 368–382 → 12.000–14.499 · ≥ 382 → 14.500–19.999. Con la eslora no se distingue la clase ≥ 20.000 TEU (todos rondan los 400 m): se asigna 14.500–19.999 (auxiliares iguales, 1.950 kW; caldera 630 en vez de 700 kW). Sensibilidad: una clase arriba y una abajo.
2. **Puerto de escala anterior:** horquilla 50–100 % para todas las escalas + muestra manual en VesselFinder para estimar la proporción EEE / no EEE y dar una cifra central. VesselFinder gratis solo muestra la situación actual (comprobado por Marcos el 13/12/2026), así que la muestra se recoge **a mano, de forma continua, hasta el corte del 15/02/2027**: en cada consulta (idealmente una al día) se anotan **todos** los portacontenedores atracados en MSC, CSP o APM o esperando en el área que aún no estén en la hoja, para no elegir a dedo. Objetivo: 80–100 escalas o más (margen de error de ±10–11 puntos en la proporción, 95 %). Hoja: `datos/muestra_puerto_anterior.csv` (columnas: fecha_consulta; hora_consulta_local; buque; MMSI; terminal; estado_en_visor; eslora_m; puerto_anterior; pais_puerto_anterior; tipo_origen = EEE / no EEE / transbordo vecino / desconocido; notas). Sesgo a declarar: si se consulta poco, las escalas largas tienen más probabilidad de salir. Si VesselFinder deja de ser viable, solo la horquilla (acordado con el tutor).
3. **Merodeo lento:** fuera del cálculo principal (coherente con `escalas-v3`); se calcula aparte como sensibilidad, con la misma fórmula y avisando de que subestima (puede haber motor principal en marcha a más de 3 kn; tabla 16 del Fourth IMO GHG Study).

### Salidas previstas
Por escala: horas, clase de TEU, t de combustible, t de CO₂ y CO₂e, coste mínimo / central / máximo. Agregados por terminal y por tamaño. Sensibilidades: umbral de 1,0 / 3,9 kn y mínimo de 1 h / 3 h (de `escalas-v3`), merodeo lento, precio EUA mínimo / máximo.

### Limitaciones
Potencias medias de la flota mundial (los contenedores frigoríficos suben el consumo); año de construcción desconocido (se usa 2001+, el consumo más bajo); TEU estimados por eslora; puerto anterior solo en una muestra.

---

## Esperas sin terminar: análisis de supervivencia (`supervivencia-v1`, PROPUESTA del 16/12/2026)

> **Propuesta, sin programar ni desplegar.** Reglas de Marcos (encargo del 16/12/2026); falta su
> aprobación final y la del tutor. No cambia `escalas-v3`: solo usa sus resultados.

### Qué problema resuelve
Al cortar los datos (15/02/2027) habrá buques todavía esperando. Si se descartan, la media sale más
baja de lo real, porque lo que falta son sobre todo esperas largas. El método de Kaplan-Meier usa
esas esperas «censuradas» (sin final conocido) contando solo lo que se sabe: «ha esperado al menos
X horas». Da, para cada hora, qué parte de los buques sigue esperando.

### Reglas
| Regla | Valor | Por qué |
|---|---|---|
| Escalas | Portacontenedores (atraque en MSC, CSP o APM) iniciadas desde el 08/11/2026 17:05 UTC | Igual que las esperas de `escalas-v3` |
| Origen del tiempo | Inicio de la espera (espera total en el área) | Definición de `escalas-v3` |
| Evento | Fin de la espera: el buque arranca hacia el atraque | Definición de `escalas-v3` |
| Censurada | Sigue esperando en el corte, o se pierde su señal antes de terminar | Se sabe que esperó al menos hasta ahí |
| Se van sin atracar | Principal: fuera. Sensibilidad: censuradas cuando se van. Se cuentan siempre | No terminan en un atraque; no se sabe cuánto habrían esperado |
| Escalas sin espera (menos de 1 h) | (a) solo los que esperan; (b) todas, con 0 h | (a) «Si me toca esperar, ¿cuánto?»; (b) «Si voy a València, ¿cuánto espero?» |
| Grupos | Total, terminal y tamaño (clases de eslora de `emisiones-v1`) | Comparar |
| Prueba entre terminales | *Log-rank*: dice si la diferencia entre curvas podría ser casualidad | Prueba habitual con este método |

**Para identificar un portacontenedor que aún espera** (todavía no se sabe su terminal), se acepta si
el mismo buque ya ha atracado antes en una terminal de contenedores. Los demás entran solo en una
sensibilidad. Es una regla añadida en el ensayo: **pendiente de que Marcos la apruebe.**

### Resultados que dará
Curva de supervivencia; mediana con intervalo de confianza del 95 %; probabilidad de esperar más de
12, 24 y 48 h; comparación con la media «ingenua» (solo esperas terminadas) y con el índice de la
Autoridad Portuaria (1.er semestre de 2026, ≈ 44,8 h de media). **Esta última no es una comparación
directa:** la APV mide el fondeo en la Zona II y aquí se mide la espera total en el área, en otro
periodo.

### Ensayo de solo lectura (PROVISIONAL, no citable)
Calculado el 16/12/2026 con datos del 08/11/2026 17:05 al 16/12/2026 20:10 UTC.

| | Esperas (sin terminar) | Mediana (IC 95 %) | Más de 12 h | Más de 24 h | Más de 48 h |
|---|---|---|---|---|---|
| (a) Solo los que esperan | 191 (3) | 12,2 h (10,5–15,4) | 51 % | 32 % | 20 % |
| (a) MSC | 77 (0) | 8,0 h (5,5–10,8) | 30 % | 16 % | 6 % |
| (a) CSP | 76 (1) | 25,1 h (16,0–38,6) | 74 % | 51 % | 32 % |
| (a) APM | 37 (1) | 10,6 h (7,2–16,3) | 46 % | 23 % | 20 % |
| (b) Todas las escalas | 268 (3) | 6,7 h (4,5–9,7) | 36 % | 22 % | 14 % |

- **Hoy el método cambia poco** (mediana de 12,0 a 12,2 h), porque solo hay 3 esperas sin terminar
  seguras. Con todas las sensibilidades juntas, la mediana sube a 15,4 h.
- **Las cifras por terminal están en duda** por el recinto de MSC (ver LIMITACIONES.md).
- Curvas: `informes/2026-12-16_kaplan_meier_terminales.png`. Detalle:
  `informes/2026-12-16_revision_fuentes_huecos.md`.

### Programación (cuando se apruebe)
El cálculo son unas pocas decenas de líneas de Python: no hace falta instalar nada en el servidor.
El ensayo se hizo en el PC con la librería `lifelines`, que serviría para comprobarlo.

### Limitaciones
- De un buque que aún espera no se conoce la terminal: las curvas por terminal casi no tienen
  esperas censuradas.
- El método supone que la censura no depende de la espera. En el corte de datos se cumple; en los
  buques que se van cansados de esperar, seguramente no (por eso van aparte).
- `escalas-v3` excluye las esperas de más de 10 días, lo que baja algo el resultado (2 casos en el
  ensayo).

### Referencias
- Kaplan, E. L., & Meier, P. (1958). Nonparametric estimation from incomplete observations. *Journal
  of the American Statistical Association, 53*(282), 457–481.
  https://doi.org/10.1080/01621459.1958.10501452 (DOI comprobado el 16/12/2026).
- Enerstvedt, V. (2025). *The cost of weather: Modeling weather delay in bulk shipping* (NHH
  Discussion Paper 2025/4). https://doi.org/10.2139/ssrn.5123997 (documento de trabajo, leído solo el
  resumen: duración de los retrasos por mal tiempo en puerto, con un modelo de supervivencia de Cox).
- No se ha encontrado ningún artículo revisado que aplique Kaplan-Meier a la espera en fondeo de
  portacontenedores.
