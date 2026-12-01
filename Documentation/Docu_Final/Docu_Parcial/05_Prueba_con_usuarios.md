# Prueba con usuarios del CMI (RNF02)

Material para la prueba de usabilidad de la issue #22 (punto 4) y de la Sección 10.4 de la memoria. Contiene el guion de la sesión, las tareas con sus respuestas, la hoja de registro, el cuestionario SUS y la plantilla de la evaluación heurística.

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
- No se guarda ningún dato personal. Cada participante se identifica como P1, P2…; solo se anota su perfil.

## 2. Preparación (antes de cada sesión)

1. Abrir `PowerBI/CMI_Educacion_Primaria.pbip` en Power BI Desktop con los datos actualizados.
2. Dejar el informe en el **panel estratégico**, con **Año = 2025**, **Competencia = Todas** y la casilla de gráficos de evolución **sin marcar**. Si un participante anterior cambió algo, volver a este estado (o cerrar sin guardar y reabrir).
3. Ocultar los paneles laterales de Power BI (Filtros, Visualizaciones, Datos) para que solo se vea el informe.
4. Tener a mano un cronómetro (el del móvil sirve) y una copia de la hoja de registro (Sección 5).
5. Duración prevista: 20–25 minutos por participante.

## 3. Guion de la moderadora

Leer al empezar:

> Gracias por participar. Voy a enseñarte un cuadro de mando con los resultados de la prueba de competencias de sexto de primaria en Cataluña. No se evalúa a ti, sino al cuadro de mando: si algo no se entiende, el fallo es del diseño.
>
> Te pediré diez tareas cortas. Intenta hacerlas sola o solo y, si puedes, di en voz alta lo que piensas mientras buscas. No te puedo ayudar durante la tarea; si te quedas bloqueado, dímelo y pasamos a la siguiente.
>
> Al final rellenarás un cuestionario de diez preguntas. No se guarda ningún dato personal. ¿Empezamos?

Durante la sesión:

- Leer cada tarea en voz alta (o darla impresa) y poner en marcha el cronómetro.
- No ayudar ni dar pistas. Si la persona pregunta, responder: «¿Qué harías tú?».
- Parar el cronómetro cuando dé la respuesta o cuando se rinda. Tiempo máximo por tarea: 3 minutos.
- Anotar dudas, comentarios y errores (por ejemplo, «busca el área en la tarjeta en vez de en el gráfico»).

## 4. Tareas

Las tareas siguen los casos de uso de la memoria. Las respuestas esperadas salen de los ficheros de validación (`validacion/resultados/`) y son solo para la moderadora.

**Hoja para el participante** (se puede imprimir solo esta tabla):

| N.º | Tarea |
|---|---|
| T1 | ¿Cuál es la puntuación media global de 2025? ¿Ha mejorado o empeorado respecto a la convocatoria anterior? |
| T2 | En 2025, ¿qué competencia es la que más ha bajado respecto a la convocatoria anterior? |
| T3 | Mirando todas las convocatorias, ¿en qué año obtuvo Matemáticas su puntuación media más alta? |
| T4 | ¿Qué porcentaje de puntuaciones estaba en nivel bajo en la convocatoria de 2019? |
| T5 | Ve al panel de inspección. En Matemáticas 2025, ¿qué área territorial tiene la media más baja y cuántos puntos está por debajo de Cataluña? |
| T6 | En el mismo panel, en Lengua francesa 2025, ¿Girona está por encima o por debajo de Cataluña? ¿Es una situación favorable o desfavorable? |
| T7 | En Matemáticas 2025, ¿quién obtiene mejor puntuación, los niños o las niñas? ¿Por cuántos puntos? |
| T8 | Ve al panel de dirección de centro. Imagina que diriges un centro **público** del **Vallès Occidental** en un municipio de **más de 100.000 habitantes**. En Lengua castellana 2025, ¿tu contexto está mejor o peor que Cataluña? |
| T9 | Sin ningún filtro de contexto, ¿qué parte (subcompetencia) de Matemáticas tiene la puntuación más baja en 2025? |
| T10 | En Lengua inglesa 2025, ¿qué porcentaje de las puntuaciones está en el nivel de logro alto? |

**Respuestas y criterio de éxito** (solo para la moderadora):

| N.º | Caso de uso | Panel | Respuesta esperada | Se da por completada si… |
|---|---|---|---|---|
| T1 | CU02 | Estratégico | 72,5; empeora (variación −1,7, ▼ Desfavorable) | Da la media y dice que empeora |
| T2 | CU02 | Estratégico | Ciencias (−8,2 puntos) | Nombra Ciencias |
| T3 | CU06 | Estratégico | 2014 (81,0) | Dice 2014 |
| T4 | CU05 | Estratégico | 15,1 % (cambiando el año a 2019) | Da un valor entre 15,0 y 15,2 % |
| T5 | CU03, CU10 | Táctico | Barcelonès, −3,6 puntos | Nombra Barcelonès y la diferencia aproximada |
| T6 | CU07 | Táctico | Por debajo (−4,0); ▼ Desfavorable | Dice «por debajo» y «desfavorable» |
| T7 | CU03 | Táctico | Los niños, por 4,6 puntos | Dice «niños» y un valor cercano a 4,6 |
| T8 | CU04, CU07 | Operativo | La que muestre la tarjeta «Estado de K01» con los tres filtros bien puestos | Pone los tres filtros y lee el estado |
| T9 | CU08 | Operativo | Relaciones y cambio (66,1) | Nombra «Relaciones y cambio» |
| T10 | CU09 | Operativo | 39,4 % | Da un valor cercano a 39 % |

Si la respuesta es correcta pero la persona necesitó más de 3 minutos o una pista, se anota como **parcial**.

## 5. Hoja de registro

Una hoja por participante.

**Participante:** P__ **Perfil:** ______________ **Fecha:** ___/___/2026 **¿Ha usado Power BI antes?** Sí / No

| Tarea | Resultado (✓ completada / ~ parcial / ✗ no completada) | Tiempo (s) | Errores o dudas observadas |
|---|---|---|---|
| T1 | | | |
| T2 | | | |
| T3 | | | |
| T4 | | | |
| T5 | | | |
| T6 | | | |
| T7 | | | |
| T8 | | | |
| T9 | | | |
| T10 | | | |

**Comentarios del participante al terminar** (qué le ha costado, qué cambiaría):

&nbsp;

&nbsp;

## 6. Cuestionario SUS

Se rellena al terminar las tareas, sin ayuda y sin pensarlo mucho. Versión en castellano del System Usability Scale (Brooke, 1996).

**Participante:** P__

Marca de 1 (totalmente en desacuerdo) a 5 (totalmente de acuerdo):

| N.º | Afirmación | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Creo que me gustaría usar este cuadro de mando con frecuencia. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2 | He encontrado el cuadro de mando innecesariamente complejo. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3 | He pensado que el cuadro de mando era fácil de usar. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4 | Creo que necesitaría la ayuda de una persona con conocimientos técnicos para usarlo. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 5 | Las distintas funciones del cuadro de mando están bien integradas. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 6 | He encontrado demasiadas incoherencias en el cuadro de mando. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 7 | Imagino que la mayoría de las personas aprenderían a usarlo muy rápidamente. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 8 | He encontrado el cuadro de mando muy engorroso de usar. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 9 | Me he sentido con mucha seguridad al usar el cuadro de mando. | ☐ | ☐ | ☐ | ☐ | ☐ |
| 10 | He necesitado aprender muchas cosas antes de poder usarlo. | ☐ | ☐ | ☐ | ☐ | ☐ |

**Cálculo de la puntuación** (lo hace la moderadora):

1. Preguntas impares (1, 3, 5, 7, 9): respuesta − 1.
2. Preguntas pares (2, 4, 6, 8, 10): 5 − respuesta.
3. Sumar los diez valores y multiplicar por 2,5. El resultado va de 0 a 100.
4. La puntuación del CMI es la media de todos los participantes. Criterio de RNF02: **68 o más**.

Ejemplo: respuestas 4, 2, 4, 1, 4, 2, 5, 2, 4, 2 → (3+3+3+4+3+3+4+3+3+3) × 2,5 = 80.

## 7. Evaluación heurística

La hace la estudiante (o una persona con conocimientos de diseño de interfaces) recorriendo los tres paneles, sin participantes. Se usan las diez heurísticas de Nielsen (1993). Gravedad: 0 = no es un problema, 1 = estético, 2 = menor, 3 = importante, 4 = grave.

| N.º | Heurística | Problema encontrado (panel y elemento) | Gravedad (0–4) |
|---|---|---|---|
| H1 | Visibilidad del estado del sistema (¿se ve qué filtros están aplicados?) | | |
| H2 | Coincidencia entre el sistema y el mundo real (términos de los informes oficiales) | | |
| H3 | Control y libertad del usuario (¿se puede deshacer un filtro fácilmente?) | | |
| H4 | Coherencia y estándares (mismos nombres y colores en los tres paneles) | | |
| H5 | Prevención de errores (¿se puede llegar a una vista engañosa?) | | |
| H6 | Reconocer antes que recordar (¿hace falta recordar qué es cada KPI?) | | |
| H7 | Flexibilidad y eficiencia de uso | | |
| H8 | Diseño estético y minimalista (¿sobra información?) | | |
| H9 | Ayuda a reconocer, diagnosticar y recuperarse de errores (tarjetas con «—», avisos) | | |
| H10 | Ayuda y documentación (subtítulos, avisos, guía de uso) | | |

## 8. Resultados

Al terminar todas las sesiones, pasar a Claude (o a la memoria) esta tabla:

| Participante | Perfil | Tareas completadas (de 10) | Parciales | Tiempo total (min) | SUS |
|---|---|---|---|---|---|
| P1 | | | | | |
| P2 | | | | | |
| P3 | | | | | |
| P4 | | | | | |
| P5 | | | | | |
| **Media** | | | | | |

Además: los comentarios que se repitan en varios participantes y los problemas de la evaluación heurística con gravedad 3 o 4. Con eso se redacta la Sección 10.4 y se decide si hace falta algún cambio en los paneles antes de la entrega.
