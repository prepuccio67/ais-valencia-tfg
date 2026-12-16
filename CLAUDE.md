# Instrucciones para Claude Code — sistema AIS del TFG

Este repositorio es la herramienta de datos del TFG de Marcos (GGTL, UPV): captura AIS
del Puerto de València y análisis de tiempos de espera en las terminales de contenedores.
Marcos sabe poco de programación: explica los pasos en lenguaje sencillo y en castellano.

## Al terminar cada sesión de trabajo (obligatorio)
Otra conversación de Claude (el proyecto «TFG» en claude.ai, que hace de tutor académico)
lee estos archivos para saber qué se ha hecho aquí. Antes de dar por terminada una sesión
en la que haya cambiado algo:

1. **`ROADMAP.md`**: mueve lo terminado a «Hecho», actualiza «En curso» y «Pendiente» y
   cambia la fecha de «Última actualización».
2. **`DECISIONES.md`**: añade una entrada `D-xx · fecha · título` por cada decisión nueva.
3. **`METODO.md`** y **`LIMITACIONES.md`**: actualízalos si cambia un método o aparece una
   limitación nueva.
4. **`../md/00_estado_TFG.md`** (fuera del repositorio, en `Desktop\TFG\md`):
   - añade una línea en «Hecho» con la fecha y un resumen de una frase;
   - actualiza «Pendiente esta semana» y la fecha de «Última actualización»;
   - si hay resultados con cifras (escalas, esperas, error de la ETA, CO₂…), anótalos en
     una línea con la fecha y el periodo de datos que cubren.
5. Haz commit de los cambios de documentación junto con el código.

## Todo dato encontrado se cita y se guarda (regla de Marcos, 16/12/2026)
Cualquier dato, cifra, norma, licencia o afirmación que salga de una fuente externa se guarda
**en la misma sesión**, sin esperar a que Marcos lo pida:

1. **Referencia APA 7** en `../02_bibliografia/bibliografia_APA.md` (la lista central), con enlace,
   fecha de consulta y estado de comprobación. Lo no confirmado lleva `[VERIFICAR]`; nunca se inventa.
2. **Una fila en «Índice de datos encontrados»** de ese archivo: dato, fuente, página o apartado
   exacto, fecha y capítulo de la memoria.
3. **Copia del documento**: PDF en `../02_bibliografia/pdf/`; páginas web que puedan cambiar o
   desaparecer, en PDF en `../02_bibliografia/web/` con la fecha en el nombre.
4. **El enlace junto al dato** en el informe o documento donde se use.
5. Los resultados propios llevan periodo de datos, fecha de cálculo, informe del que salen y la
   frase de fuentes AIS de `LIMITACIONES.md`. Se distingue siempre lo que dice la fuente de lo deducido.

## Nunca
- Escribas en estos archivos claves, tokens ni contenido de `.env` o `clave_api.txt`
  (el repositorio es público).
- Incluyas datos internos de la empresa de prácticas de Marcos ni nombres de sus clientes.
