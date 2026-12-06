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
Retrieval-Augmented Generation_Dayan
Author: Dayan-18

Dev.to article: $ArticleUrl
Public repository: https://github.com/Dayan-18/Retrieval-Augmented-Generation_Dayan
Public application: $DemoUrl
"@ | Set-Content -LiteralPath $textPath -Encoding UTF8
$zipPath = Join-Path $submissionPath 'Retrieval-Augmented-Generation_Dayan-submission.zip'
Compress-Archive -LiteralPath $textPath -DestinationPath $zipPath -Force
Write-Output "Submission ZIP created: $zipPath"
