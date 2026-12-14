# Offline OneCore voices and native word timings. Windows PowerShell 5.1.
param([Parameter(Mandatory)][string]$Request)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$spec = Get-Content -Raw -Encoding UTF8 -LiteralPath $Request | ConvertFrom-Json
$synth = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]::new()
try {
    $voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices |
        Where-Object { $_.DisplayName -eq $spec.voice -or $_.Language -eq $spec.voice -or
                       $_.Language.Split('-')[0] -eq $spec.voice } | Select-Object -First 1
    if (-not $voice) { throw "Install a Windows speech voice for $($spec.voice)" }
    $synth.Voice = $voice
    $synth.Options.IncludeWordBoundaryMetadata = $true
    $synth.Options.AppendedSilence = 'Min'
    $synth.Options.SpeakingRate = [Math]::Min(3.0, [Math]::Max(0.5, $spec.rate / 195.0))
    $synth.Options.AudioPitch = [Math]::Pow(2, ($spec.pitch - 50) / 120.0)
    $type = [Windows.Media.SpeechSynthesis.SpeechSynthesisStream,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
    $method = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
    } | Select-Object -First 1
    $op = $synth.SynthesizeTextToStreamAsync($spec.text)
    $speech = $method.MakeGenericMethod($type).Invoke($null, @($op)).GetAwaiter().GetResult()
    $reader = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($speech)
    $file = [System.IO.File]::Create($spec.out)
    try {
        $reader.CopyTo($file)
        $words = @(foreach ($track in $speech.TimedMetadataTracks) {
            foreach ($cue in $track.Cues) {
                [pscustomobject]@{
                    text = $cue.Text
                    start = $cue.StartTime.TotalSeconds
                    end = $cue.StartTime.TotalSeconds + $cue.Duration.TotalSeconds
                }
            }
        })
        ConvertTo-Json -InputObject $words -Compress | Set-Content -LiteralPath "$($spec.out).json" -Encoding UTF8
        Write-Output "Windows speech: $($voice.DisplayName)"
    } finally {
        $file.Dispose()
        $reader.Dispose()
    }
} finally {
    $synth.Dispose()
}
