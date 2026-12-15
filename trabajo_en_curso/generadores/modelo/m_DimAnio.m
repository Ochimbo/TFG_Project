let
    // Años con datos, tal como quedan en stg_Evaluaciones (Anio = entero de ANY)
    AniosConDatos = List.Sort(List.Distinct(Table.Column(stg_Evaluaciones, "Anio"))),
    UltimoAnio = List.Max(AniosConDatos),
    // Notas de las convocatorias especiales (2020 no tuvo prueba por la COVID-19)
    // y lo que se corrigió o marcó en cada convocatoria (página de calidad de los datos; reglas del informe de calidad)
    Notas = [
        #"2010" = "Hábitat y edad no fiables: no se usan (R12, R18)",
        #"2011" = "Comprensión oral de inglés y lectora de catalán, fuera de serie (R27)",
        #"2013" = "Expresión escrita de inglés, fuera de serie (R27)",
        #"2014" = "Expresión escrita de inglés, fuera de serie; hábitat no fiable en un bloque de Baix Llobregat (R12, R27)",
        #"2015" = "Inglés: escrita no válida y puntuaciones censuradas; dimensiones de matemáticas fuera de serie (R25–R28)",
        #"2016" = "Columnas de francés desordenadas, corregidas (R04); inglés fuera de serie (R27, R28); fechas de nacimiento de relleno (R19)",
        #"2017" = "Columnas de castellano desordenadas, corregidas (R03)",
        #"2018" = "Expresión escrita de catalán censurada; niveles de catalán no comparables (R26, R28); fechas de nacimiento de relleno (R19)",
        #"2019" = "Niveles de logro de matemáticas no comparables (R28)",
        #"2020" = "Sin prueba por la COVID-19",
        #"2021" = "Primera convocatoria tras la COVID-19 (se compara con 2019)",
        #"2022" = "Niveles de logro de francés no comparables (R28)",
        #"2024" = "Barcelona Comarques pasa a ser el Barcelonès; la Cerdanya pasa de Girona a Alt Pirineu i Aran (R14)"
    ],
    // Una fila por año de 2009 al último con datos, 2020 incluido. IndiceConvocatoria numera
    // 1..N solo los años con prueba: las comparaciones temporales usan este índice, no Anio - 1.
    // TipoConvocatoria repite TieneConvocatoria en texto para el segmentador que quita 2020 de la evolución.
    Filas = List.Transform(
        {2009..UltimoAnio},
        (anio) =>
            let
                Posicion = List.PositionOf(AniosConDatos, anio),
                TieneDatos = Posicion >= 0
            in
                {
                    anio,
                    anio,
                    Text.From(anio - 1) & "-" & Text.From(anio),
                    TieneDatos,
                    if TieneDatos then "Solo años con prueba (sin 2020)" else "Año sin prueba (2020)",
                    if TieneDatos then Posicion + 1 else null,
                    anio = UltimoAnio,
                    Record.FieldOrDefault(Notas, Text.From(anio), "")
                }
    ),
    Resultado = #table(
        type table [
            AnioKey = Int64.Type,
            Anio = Int64.Type,
            Curso = text,
            TieneConvocatoria = logical,
            TipoConvocatoria = text,
            IndiceConvocatoria = Int64.Type,
            EsUltimaConvocatoria = logical,
            NotaConvocatoria = text
        ],
        Filas
    )
in
    Resultado
