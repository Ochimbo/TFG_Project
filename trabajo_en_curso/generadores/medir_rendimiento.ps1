# Mide el tiempo de las consultas de la prueba de rendimiento (RNF01, Sección 10.3 de la memoria) contra el motor local
# de Power BI Desktop. Antes: abrir PowerBI/CMI_Educacion_Primaria.pbip y generar las consultas con
# gen_consultas_rendimiento.py. El puerto está en msmdsrv.port.txt, dentro de la carpeta AnalysisServicesWorkspaces
# de Power BI Desktop (en la versión de la Store, %USERPROFILE%\Microsoft\Power BI Desktop Store App\...).
#
# Uso: .\medir_rendimiento.ps1 -Port <puerto> -Consultas consultas_rendimiento.json -Salida mediciones.csv
#      .\medir_rendimiento.ps1 -Port <puerto> -Dax "EVALUATE ..."   (consulta suelta, para comprobar valores)
# Cada interacción se ejecuta -Repeticiones veces: la primera con la caché del motor vacía (ClearCache).
param(
    [int]$Port,
    [string]$Dax = "",
    [string]$Consultas = "",
    [string]$Salida = "",
    [int]$Repeticiones = 3
)
$ErrorActionPreference = "Stop"
# Cliente ADOMD que trae Power BI Desktop, copiado a TEMP.
$pbi = (Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation
$dll = Join-Path $env:TEMP "Microsoft.PowerBI.AdomdClient.dll"
if (-not (Test-Path $dll)) { Copy-Item (Join-Path $pbi "bin\Microsoft.PowerBI.AdomdClient.dll") $dll }
try { Add-Type -Path $dll } catch { }   # avisa de tipos que no se usan; la conexión funciona igual
$c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$c.Open()
$db = $c.Database

function Invoke-Dax([string]$q) {
    $cmd = $c.CreateCommand(); $cmd.CommandTimeout = 120; $cmd.CommandText = $q
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $r = $cmd.ExecuteReader(); $n = 0
    while ($r.Read()) { $n++ }
    $r.Close(); $sw.Stop()
    return @($sw.Elapsed.TotalMilliseconds, $n)
}

function Clear-EngineCache {
    $cmd = $c.CreateCommand()
    $cmd.CommandText = "<ClearCache xmlns=""http://schemas.microsoft.com/analysisservices/2003/engine""><Object><DatabaseID>$db</DatabaseID></Object></ClearCache>"
    [void]$cmd.ExecuteNonQuery()
}

if ($Dax) {
    $cmd = $c.CreateCommand(); $cmd.CommandText = $Dax; $r = $cmd.ExecuteReader()
    while ($r.Read()) { $vals = for ($i = 0; $i -lt $r.FieldCount; $i++) { $r.GetValue($i) }; $vals -join " | " }
    $r.Close(); $c.Close(); return
}

$qs = Get-Content $Consultas -Raw -Encoding UTF8 | ConvertFrom-Json
$filas = New-Object System.Collections.Generic.List[object]
$grupos = $qs | Group-Object { $_.pagina + "||" + $_.escenario }
foreach ($g in $grupos) {
    for ($rep = 1; $rep -le $Repeticiones; $rep++) {
        if ($rep -eq 1) { Clear-EngineCache }
        foreach ($q in $g.Group) {
            try { $t = Invoke-Dax $q.dax; $err = "" } catch { $t = @(-1, 0); $err = $_.Exception.Message.Split("`n")[0] }
            $filas.Add([pscustomobject]@{ pagina = $q.pagina; escenario = $q.escenario; visual = $q.visual; tipo = $q.tipo; repeticion = $rep; cache = $(if ($rep -eq 1) { "fria" } else { "caliente" }); ms = [math]::Round($t[0], 1); filas = $t[1]; error = $err })
        }
    }
}
$filas | Export-Csv -Path $Salida -NoTypeInformation -Encoding UTF8
$c.Close()
"Hecho: $($filas.Count) mediciones en $Salida"
