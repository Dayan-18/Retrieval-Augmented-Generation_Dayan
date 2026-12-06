param(
    [Parameter(Mandatory=$true)][string]$ArticuloUrl,
    [Parameter(Mandatory=$true)][string]$DemoUrl
)
$ErrorActionPreference = 'Stop'
if ($ArticuloUrl -notmatch '^https://dev\.to/[^/]+/.+' -or $ArticuloUrl -match 'TU_USUARIO|TU_ARTICULO') {
    throw 'Escribe la URL real y completa del artículo publicado en Dev.to.'
}
if ($DemoUrl -notmatch '^https://huggingface\.co/spaces/[^/]+/[^/]+/?$' -or $DemoUrl -match 'TU_USUARIO') {
    throw 'Escribe la URL real del Space publicado en Hugging Face.'
}
$projectRoot = Split-Path -Parent $PSScriptRoot
$deliveryPath = Join-Path $projectRoot 'entrega'
New-Item -ItemType Directory -Force -Path $deliveryPath | Out-Null
$textPath = Join-Path $deliveryPath 'enlaces.txt'
@"
Actividad Grupal 01-U3: Retrieval-Augmented Generation
Autor: Dayan-18

Articulo Dev.to: $ArticuloUrl
Repositorio publico: https://github.com/Dayan-18/ActGrupal
Aplicacion publica: $DemoUrl
"@ | Set-Content -LiteralPath $textPath -Encoding UTF8
$zipPath = Join-Path $deliveryPath 'Actividad-RAG-Dayan-18.zip'
Compress-Archive -LiteralPath $textPath -DestinationPath $zipPath -Force
Write-Output "ZIP de enlaces creado: $zipPath"
