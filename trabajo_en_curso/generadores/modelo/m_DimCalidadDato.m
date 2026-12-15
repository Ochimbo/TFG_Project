let
    // R25-R28: máscara de 4 bits {bit, descripción}. CalidadKey 0..15 = suma de los bits activos.
    // 1 NoValida (R25), 2 Censurada (R26), 4 NoComparableSerie (R27), 8 NivelNoComparable (R28).
    Bits = {{1, "No válida"}, {2, "Censurada"}, {4, "No comparable en la serie"}, {8, "Nivel no comparable"}},
    // MotivoPrincipal: el primer problema de la lista Bits, que va de más a menos grave, para que el gráfico de la
    // página de calidad tenga una sola categoría por puntuación. MotivoOrden: su posición (0 = Válido).
    Filas = List.Transform(
        {0..15},
        (clave) =>
            let
                Activos = List.Select(Bits, (bit) => Number.BitwiseAnd(clave, bit{0}) <> 0),
                Primero = List.First(Activos, null)
            in
                {
                    clave,
                    Number.BitwiseAnd(clave, 1) <> 0,
                    Number.BitwiseAnd(clave, 2) <> 0,
                    Number.BitwiseAnd(clave, 4) <> 0,
                    Number.BitwiseAnd(clave, 8) <> 0,
                    if clave = 0 then "Válido" else Text.Combine(List.Transform(Activos, (bit) => bit{1}), "; "),
                    if Primero = null then "Válido" else Primero{1},
                    if Primero = null then 0 else List.PositionOf(Bits, Primero) + 1
                }
    ),
    Resultado = #table(
        type table [
            CalidadKey = Int64.Type,
            NoValida = logical,
            Censurada = logical,
            NoComparableSerie = logical,
            NivelNoComparable = logical,
            DescripcionCalidad = text,
            MotivoPrincipal = text,
            MotivoOrden = Int64.Type
        ],
        Filas
    )
in
    Resultado
