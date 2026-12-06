param(
    [Parameter(Mandatory=$true)][string]$ArticleUrl,
    [Parameter(Mandatory=$true)][string]$DemoUrl
)
$ErrorActionPreference = 'Stop'
if ($ArticleUrl -notmatch '^https://dev\.to/[^/]+/.+' -or $ArticleUrl -match 'YOUR_USERNAME|YOUR_ARTICLE') {
    throw 'Enter the full URL of your published Dev.to article.'
}
if ($DemoUrl -notmatch '^https://huggingface\.co/spaces/[^/]+/[^/]+/?$' -or $DemoUrl -match 'YOUR_USERNAME') {
    throw 'Enter the actual URL of your published Hugging Face Space.'
}
$projectRoot = Split-Path -Parent $PSScriptRoot
$submissionPath = Join-Path $projectRoot 'submission'
New-Item -ItemType Directory -Force -Path $submissionPath | Out-Null
$textPath = Join-Path $submissionPath 'links.txt'
@"
Group Activity 01-U3: Retrieval-Augmented Generation
Author: Dayan-18

Dev.to article: $ArticleUrl
Public repository: https://github.com/Dayan-18/ActGrupal
Public application: $DemoUrl
"@ | Set-Content -LiteralPath $textPath -Encoding UTF8
$zipPath = Join-Path $submissionPath 'RAG-Activity-Dayan-18.zip'
Compress-Archive -LiteralPath $textPath -DestinationPath $zipPath -Force
Write-Output "Submission ZIP created: $zipPath"
