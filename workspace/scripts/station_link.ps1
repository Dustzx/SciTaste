# Foreground presence only. No shell commands are accepted from the hub.
param([string]$Origin = 'http://127.0.0.1:18769')
$ErrorActionPreference = 'Stop'
if ($Origin -cnotmatch '^(https://[a-zA-Z0-9.-]+|http://127\.0\.0\.1)(:[0-9]{1,5})?$') {
    throw 'Use HTTPS or an IPv4 loopback preview.'
}
Write-Host "SciTaste presence only. Destination $Origin"
$secret = Read-Host 'One-time device code' -AsSecureString
$ticket = [Net.NetworkCredential]::new('', $secret).Password
try {
    $body = @{ invite = $ticket } | ConvertTo-Json -Compress
    $device = Invoke-RestMethod -Uri "$Origin/v1/redeem" -Method Post -ContentType 'application/json' -MaximumRedirection 0 -TimeoutSec 10 -Body $body
} finally {
    $ticket = $null
    $body = $null
    $secret.Dispose()
}
if (!$device.key -or !$device.node) {throw 'Invalid device response'}
$headers = @{ Authorization = 'Bearer ' + $device.key }
$pulse = @{ node = $device.node; protocol = '1' } | ConvertTo-Json -Compress
Write-Host 'Registered. Press Ctrl+C to stop.'
while ($true) {
    try {
        $null = Invoke-RestMethod -Uri "$Origin/v1/heartbeat" -Method Post -ContentType 'application/json' -MaximumRedirection 0 -TimeoutSec 10 -Headers $headers -Body $pulse
    } catch {
        if ([int]$_.Exception.Response.StatusCode -in 401,403) {throw 'Device removed'}
        Write-Warning 'Service unavailable. Retrying.'
    }
    Start-Sleep -Seconds 30
}
