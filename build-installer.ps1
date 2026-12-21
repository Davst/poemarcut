[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version,
    [string]$Python = "$PSScriptRoot\.venv\Scripts\python.exe"
)
$ErrorActionPreference = 'Stop'
function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
$priorPath = $env:PYTHONPATH
$priorQt = $env:QT_QPA_PLATFORM
Push-Location $PSScriptRoot
try {
    $sdk = '1.2.161'
    $tools = "build\vpk-$sdk"
    $vpk = "$tools\vpk.exe"
    if (!(Test-Path $vpk)) {
        Invoke-Checked dotnet @('tool','install','vpk','--tool-path',$tools,'--version',$sdk)
    }
    Invoke-Checked $Python @('-m','pip','install',"velopack==$sdk",'pyinstaller>=6.16,<7','pytest>=9,<10')
    $env:PYTHONPATH = "$PSScriptRoot\src"
    $sourceVersion = & $Python -c 'from poemarcut import __version__; print(__version__)'
    if ($sourceVersion -ne $Version) { throw "Expected source version $Version, found $sourceVersion" }
    $env:QT_QPA_PLATFORM = 'offscreen'
    Invoke-Checked $Python @('-m','pytest','-q')
    $stage = "build\installer-$Version"
    $out = "dist\release-$Version"
    Invoke-Checked $Python @('-m','PyInstaller','--noconfirm','--onedir','--windowed',
        '--name','PoEMarcut','--icon',"$PSScriptRoot\assets\icon.ico",'--add-data',"$PSScriptRoot\assets;assets",
        '--paths','src','--workpath','build\installer','--specpath','build',
        '--distpath',$stage,'--log-level','WARN','src\installed.py')
    Invoke-Checked $vpk @('pack','--packId','Davst.PoEMarcut','--packTitle','PoEMarcut',
        '--packVersion',$Version,'--packDir',"$stage\PoEMarcut",'--mainExe','PoEMarcut.exe',
        '--icon','assets\icon.ico','--runtime','win-x64','--delta','None','--outputDir',$out)
    Get-ChildItem $out
} finally {
    $env:PYTHONPATH = $priorPath
    $env:QT_QPA_PLATFORM = $priorQt
    Pop-Location
}
