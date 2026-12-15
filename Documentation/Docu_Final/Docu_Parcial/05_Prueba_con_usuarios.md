# Prueba con usuarios del CMI (RNF02)

Resumen de la prueba de usabilidad de la issue #22 y de la Sección 10.4 de la memoria. El material que se imprime está en
[`../Prueba_usuarios/`](../Prueba_usuarios/): el cuadernillo del participante, el de la moderadora y la plantilla Excel
para registrar los resultados. Si este documento y los cuadernillos no coinciden, valen los cuadernillos.

**Criterio de aceptación (RNF02):** al menos 5 participantes y una puntuación SUS media de 68 o más.

---

## 1. Participantes

| Perfil del CMI | Panel principal | Perfiles parecidos que sirven |
|---|---|---|
| Departamento de Educación | Estratégico | Personas con experiencia en gestión, análisis de datos o políticas educativas |
| Inspección educativa | Táctico | Docentes con cargo (jefatura de estudios, coordinación), estudiantes de máster de profesorado |
| Dirección de centro | Operativo | Docentes de primaria o secundaria, directores o miembros de equipos directivos |

- Mínimo 5 personas; mejor si hay al menos una de cada perfil.
- No hace falta que conozcan Power BI: lo que se mide es si el panel se entiende sin ayuda.
- No se recoge el nombre de nadie. Cada participante se identifica con un código (P01, P02…) y firma la hoja de
  consentimiento, que le informa de que los resultados se publicarán con ese código en el repositorio del proyecto.

## 2. Material

| Fichero | Qué es | Copias |
|---|---|---|
| `Prueba_usuarios_participante.pdf` | Consentimiento, cuestionario inicial, dificultad de cada tarea (SEQ), SUS con la valoración global y preguntas abiertas. | Una por participante |
| `Prueba_usuarios_moderadora.pdf` | Guion de la sesión, tareas con las respuestas esperadas, hoja de registro, hoja de puntuación del SUS y resumen. No se entrega al participante. | Guion y tareas: una. Registro y puntuación: una por participante. |
| `Plantilla_resultados_prueba_usuarios.xlsx` | Plantilla para pasar a limpio los cuadernillos. Calcula el SUS, los resultados por participante y por tarea, el estado del RNF02 y las horas dedicadas. | Una para toda la prueba |

## 3. Sesión (unos 30 minutos)

Antes de cada sesión: proyecto abierto en Power BI Desktop con los datos actualizados, en el panel estratégico, con la
convocatoria de 2025 seleccionada y el resto de filtros sin tocar; cuadernillo impreso con el código asignado; hoja de
registro y cronómetro preparados.

1. **Bienvenida y consentimiento (3 min).** Explicar el objetivo, insistir en que se evalúa el cuadro de mando y no a la
   persona, y firmar la hoja 1 del cuadernillo.
2. **Cuestionario inicial (2 min).** Hoja 2: perfil, experiencia con cuadros de mando, con los informes de resultados y
   con datos o indicadores.
3. **Presentación (3 min).** Mostrar los tres paneles y los segmentadores, sin hacer ninguna de las tareas.
4. **Tareas (15 min).** Leer cada tarea en voz alta y pedir que piense en voz alta. Antes de cada tarea, restablecer los
   filtros. Ayudar solo si se bloquea, y anotarlo. Después de cada tarea, el participante marca la dificultad (SEQ) en la
   hoja 3.
5. **Cuestionarios finales (5 min).** Hojas 4 y 5: SUS, valoración global y comentarios. No comentar las respuestas.
6. **Cierre (2 min).** Agradecer la participación y resolver dudas.

## 4. Tareas

Las respuestas esperadas proceden de la validación independiente en Python; en el cuadro de mando aparecen redondeadas a
un decimal.

| N.º | Panel | Tarea | Respuesta esperada |
|---|---|---|---|
| 1 | Estratégico | Consulte la puntuación media de matemáticas en Cataluña en la convocatoria de 2025 y el porcentaje de alumnado con nivel bajo. | 70,4 puntos (K01) y 22,7 % (K03). |
| 2 | Estratégico | Indique qué competencia ha bajado más en 2025 respecto a la convocatoria anterior. | Ciencias: −8,2 puntos (K10). |
| 3 | Estratégico | Observe la evolución de matemáticas desde 2009. ¿En qué convocatoria se obtuvo la media más alta? ¿Qué ocurre en 2020? | 2014 (81,0 puntos). En 2020 no hubo prueba: aparece como un hueco. |
| 4 | Táctico | En matemáticas y en 2025, indique qué área territorial queda más por debajo de la media de Cataluña y por cuántos puntos. | Barcelonès: −3,6 puntos (K07). |
| 5 | Táctico | En matemáticas y en 2025, ¿puntúan más los niños o las niñas? ¿Cuál es la diferencia? | Los niños: +4,6 puntos (K04). |
| 6 | Táctico | Seleccione el área de Girona. ¿Qué posición ocupa entre las áreas en lengua castellana en 2025? | 9.ª de 12 (K09). |
| 7 | Operativo | En el panel operativo y sin definir ningún contexto, indique qué subcompetencia de matemáticas tiene la puntuación más baja en 2025. | Relaciones y cambio: 66,1 puntos (K02). |
| 8 | Operativo | Defina como contexto el área del Penedès. ¿Sus resultados de matemáticas en 2025 están por encima o por debajo de Cataluña? | Por debajo: −1,1 puntos (K07), con estado desfavorable. |
| 9 | Todos | Cambie el año a 2023 en el panel operativo y vuelva al panel estratégico. ¿Qué año muestra? | 2023: el año se mantiene entre paneles. |

**Resultado de cada tarea:** *Sí* (da la respuesta esperada sin ayuda), *Con ayuda* (la da después de una pista de la
moderadora) o *No* (no llega a la respuesta esperada o abandona). El tiempo se cuenta desde que se termina de leer la
tarea hasta que el participante da su respuesta.

**Dificultad de cada tarea (SEQ):** «En general, ¿le ha resultado fácil o difícil hacer esta tarea?», de 1 (muy difícil)
a 7 (muy fácil).

## 5. Cuestionario SUS y valoración global

Versión en castellano del System Usability Scale (Brooke, 1996), de 1 (totalmente en desacuerdo) a 5 (totalmente de
acuerdo):

| N.º | Afirmación |
|---|---|
| 1 | Creo que me gustaría usar este cuadro de mando con frecuencia. |
| 2 | El cuadro de mando me ha parecido innecesariamente complejo. |
| 3 | El cuadro de mando me ha parecido fácil de usar. |
| 4 | Creo que necesitaría la ayuda de una persona con conocimientos técnicos para poder usar este cuadro de mando. |
| 5 | Las distintas funciones del cuadro de mando están bien integradas. |
| 6 | El cuadro de mando me ha parecido demasiado inconsistente. |
| 7 | Imagino que la mayoría de las personas aprendería a usar este cuadro de mando muy rápidamente. |
| 8 | El cuadro de mando me ha parecido muy engorroso de usar. |
| 9 | Me he sentido muy seguro o segura al usar el cuadro de mando. |
| 10 | He necesitado aprender muchas cosas antes de poder manejar el cuadro de mando. |

**Cálculo:** en las afirmaciones impares la contribución es *r* − 1 y en las pares, 5 − *r*, donde *r* es la respuesta.
Si falta una respuesta, se toma *r* = 3. La puntuación SUS es la suma de las contribuciones multiplicada por 2,5 y va de
0 a 100. La puntuación del CMI es la media de todos los participantes. Ejemplo: respuestas 4, 2, 4, 1, 4, 2, 5, 2, 4, 2 →
(3+3+3+4+3+3+4+3+3+3) × 2,5 = 80.

**Valoración global:** «En conjunto, ¿cómo calificaría la facilidad de uso de este cuadro de mando?», con siete opciones:
la peor imaginable, pésima, mala, aceptable, buena, excelente y la mejor imaginable (Bangor et al., 2009).

**Preguntas abiertas:** qué le ha gustado o le ha resultado más útil, qué le ha resultado más difícil o confuso, qué
información o función echa en falta y qué cambiaría para que fuera más fácil de usar.

## 6. Resultados

1. Pasar los cuadernillos a la plantilla Excel. La hoja «Resumen» calcula, para cada participante, las tareas
   completadas sin ayuda, el SEQ medio, el SUS y la valoración global, la media de todos ellos, los resultados por tarea y
   el estado del RNF02.
2. Revisar que ningún comentario permita identificar a nadie y subir la plantilla rellenada a
   `Prueba_usuarios/resultados/`. Las hojas de papel no se suben, porque llevan la firma del participante.
3. Redactar los resultados en la Sección 10.4.2 de la memoria, actualizar la fila del RNF02 en la tabla de cumplimiento
   de los requisitos no funcionales y marcar la tarea en la issue #22.
4. Anotar las horas dedicadas a la prueba (sesiones, preparación y análisis) en la tabla de horas del seguimiento de la
   planificación.
