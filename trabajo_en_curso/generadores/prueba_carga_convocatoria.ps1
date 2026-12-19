# Prueba de carga de una convocatoria nueva (RNF09, Sección 10.1 de la memoria), contra el motor local de Power BI Desktop.
#
# Procedimiento (sobre una copia de la carpeta PowerBI, para no tocar el proyecto):
#   1. Con el proyecto original abierto: -Modo foto -Salida foto0_referencia.json
#   2. Crear una copia de Datos.csv sin la última convocatoria y, en la copia del proyecto, apuntar el parámetro
#      RutaDatos de expressions.tmdl a ese fichero. Abrir la copia y: -Modo actualizar; -Modo foto -Salida foto1.json
#   3. Cerrar Power BI sin guardar, volver a apuntar RutaDatos a Datos.csv, abrir la copia y repetir: foto2.json
#   4. Comparar con comparar_cargas.py (foto0 frente a foto1 y frente a foto2).
# El parámetro se cambia en el .tmdl porque el motor de Power BI Desktop no acepta modificarlo desde fuera.
# El puerto está en msmdsrv.port.txt, dentro de la carpeta AnalysisServicesWorkspaces de Power BI Desktop.
# Cada actualización completa tarda unos 12 minutos.
param(
    [int]$Port,
    [ValidateSet("foto", "actualizar")] [string]$Modo,
    [string]$Salida = ""
)
$ErrorActionPreference = "Stop"
# Cliente ADOMD que trae Power BI Desktop, copiado a TEMP.
$pbi = (Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation
$dll = Join-Path $env:TEMP "Microsoft.PowerBI.AdomdClient.dll"
if (-not (Test-Path $dll)) { Copy-Item (Join-Path $pbi "bin\Microsoft.PowerBI.AdomdClient.dll") $dll }
try { Add-Type -Path $dll } catch { }   # avisa de tipos que no se usan; la conexión funciona igual
$c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$c.Open(); $db = $c.Database

function Get-Rows([string]$q) {
    $cmd = $c.CreateCommand(); $cmd.CommandTimeout = 600; $cmd.CommandText = $q
    $r = $cmd.ExecuteReader(); $out = @()
    $names = for ($i = 0; $i -lt $r.FieldCount; $i++) { $r.GetName($i) }
    while ($r.Read()) {
        $o = [ordered]@{}; for ($i = 0; $i -lt $r.FieldCount; $i++) { $v = $r.GetValue($i); if ($v -is [double]) { $v = [math]::Round($v, 6) }; $o[$names[$i]] = $v }
        $out += [pscustomobject]$o
    }
    $r.Close(); return $out
}

if ($Modo -eq "foto") {
    $porAnio = Get-Rows @"
EVALUATE ADDCOLUMNS(VALUES(DimAnio[Anio]),
  "AnioKey", CALCULATE(MAX(DimAnio[AnioKey])), "Indice", CALCULATE(MAX(DimAnio[IndiceConvocatoria])),
  "Ultima", CALCULATE(SELECTEDVALUE(DimAnio[EsUltimaConvocatoria])), "TieneConv", CALCULATE(SELECTEDVALUE(DimAnio[TieneConvocatoria])),
  "Registros", CALCULATE(COUNTROWS(FactEvaluacion)), "Puntuaciones", CALCULATE(COUNTROWS(FactPuntuacion)),
  "SumaContexto", CALCULATE(SUM(FactEvaluacion[ContextoKey])), "SumaPerfil", CALCULATE(SUM(FactEvaluacion[PerfilKey])),
  "SumaPuntuacion", CALCULATE(SUM(FactPuntuacion[Puntuacion])), "SumaCalidad", CALCULATE(SUM(FactPuntuacion[CalidadKey])),
  "SumaNivel", CALCULATE(SUM(FactPuntuacion[NivelKey])), "MinID", CALCULATE(MIN(FactEvaluacion[EvaluacionID])), "MaxID", CALCULATE(MAX(FactEvaluacion[EvaluacionID])))
ORDER BY DimAnio[Anio]
"@
    $kpis = Get-Rows @"
EVALUATE SUMMARIZECOLUMNS(DimAnio[Anio], DimCompetencia[Materia], "K01", [K01 Puntuación media competencia], "K03", [K03 % alumnado nivel bajo], "K10", [K10 Variación interanual])
ORDER BY DimAnio[Anio], DimCompetencia[Materia]
"@
    $dims = Get-Rows "EVALUATE ROW(""DimAnio"", COUNTROWS(DimAnio), ""DimContextoCentro"", COUNTROWS(DimContextoCentro), ""DimPerfilAlumno"", COUNTROWS(DimPerfilAlumno), ""DimCompetencia"", COUNTROWS(DimCompetencia), ""DimNivelLogro"", COUNTROWS(DimNivelLogro), ""DimCalidadDato"", COUNTROWS(DimCalidadDato))"
    [pscustomobject]@{ por_anio = $porAnio; kpis = $kpis; dimensiones = $dims } | ConvertTo-Json -Depth 5 | Set-Content -Path $Salida -Encoding UTF8
    "Foto guardada en $Salida ($($porAnio.Count) años, $($kpis.Count) combinaciones año x competencia)"
}
else {
    # Foto del parámetro y actualización completa de todo el modelo (TMSL)
    $chk = $c.CreateCommand(); $chk.CommandText = "SELECT [Name], [Expression] FROM `$SYSTEM.TMSCHEMA_EXPRESSIONS"
    $r = $chk.ExecuteReader(); while ($r.Read()) { if ($r.GetValue(0) -eq "RutaDatos") { "RutaDatos = " + ([string]$r.GetValue(1)).Split(' ')[0] } }; $r.Close()
    $cmd = $c.CreateCommand(); $cmd.CommandTimeout = 3600
    $cmd.CommandText = '{"refresh":{"type":"full","objects":[{"database":"' + $db + '"}]}}'
    $sw = [Diagnostics.Stopwatch]::StartNew(); [void]$cmd.ExecuteNonQuery(); $sw.Stop()
    "Actualización completa en $([math]::Round($sw.Elapsed.TotalSeconds, 1)) s"
}
$c.Close()
