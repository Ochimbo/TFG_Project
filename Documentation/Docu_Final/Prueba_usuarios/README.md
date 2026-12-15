# Prueba con usuarios: material para imprimir

Versión para imprimir del material de la prueba de usabilidad (RNF02, issue #22). El Anexo B de la memoria inserta
estos dos PDF tal cual, y la Sección 10.4.1 explica cómo está hecha la prueba y cómo se calcula el SUS. Si se cambia
una tarea o una pregunta, hay que recompilar los cuadernillos y después la memoria.

| Fichero | Qué es | Copias |
|---|---|---|
| `Prueba_usuarios_participante.pdf` | Cuadernillo del participante: consentimiento, cuestionario inicial, dificultad de cada tarea (SEQ), cuestionario SUS con la valoración global, y comentarios. 5 páginas. | Una por participante |
| `Prueba_usuarios_moderadora.pdf` | Cuadernillo de la moderadora: guion de la sesión, tareas con las respuestas esperadas, hoja de registro, hoja de puntuación del SUS y resumen. 5 páginas. **No se entrega al participante.** | Guion y tareas: una. Registro y puntuación: una por participante. Resumen: una. |
| `Plantilla_resultados_prueba_usuarios.xlsx` | Plantilla para pasar a limpio los cuadernillos: participantes, resultado de cada tarea con su SEQ, SUS con la valoración global y comentarios. La hoja «Resumen» calcula los resultados por participante y por tarea, el estado del RNF02 y las horas dedicadas a la prueba. Se rellenan solo las celdas amarillas. Se genera con `trabajo_en_curso/generadores/gen_plantilla_prueba.py`. | Una para toda la prueba |

Fuentes: `participante.tex`, `moderadora.tex` y `comun.tex` (preámbulo y tabla del SUS, compartidos).

## Compilar

```bash
./compilar.sh
```

Usa Tectonic, igual que la memoria, y deja los dos PDF en esta carpeta. Después hay que compilar la memoria
(`../Memoria/Latex_Memoria/compilar.sh`) para que el Anexo B recoja los cambios.

## Después de la prueba

1. Pasar los cuadernillos a la plantilla Excel (o calcular el SUS a mano con la hoja de puntuación y pasar los resultados a la hoja de resumen).
2. Redactar los resultados en la Sección 10.4.2 de la memoria: una tabla con el perfil, las tareas completadas sin
   ayuda, el SEQ medio, el SUS y la valoración global de cada participante, la media, y las conclusiones.
3. Actualizar la fila del RNF02 en la Tabla 10.3 y marcar la tarea en la issue #22.

La plantilla Excel rellenada se sube a `resultados/`, con los participantes identificados solo por su código (P01, P02…), como indica la hoja de consentimiento. Antes de subirla hay que revisar que ningún comentario permita identificar a nadie. Las hojas de papel no se suben, porque llevan la firma del participante.
