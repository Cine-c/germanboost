# Creates the Play Store *upload key* for GermanBoost and the git-ignored keystore.properties.
# Run from the android folder:   powershell -ExecutionPolicy Bypass -File .\make-release-key.ps1
#
# keytool asks for the passwords itself, so they are never typed into a script or chat.
# BACK UP germanboost-upload.jks AND THE PASSWORD (e.g. in a password manager).
# If you lose them you cannot ship updates (unless you reset the upload key via Play Console support).

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$ks = "germanboost-upload.jks"
$alias = "upload"

if (Test-Path $ks) {
    Write-Host "$ks already exists. Not overwriting it." -ForegroundColor Yellow
} else {
    keytool -genkeypair -v -keystore $ks -alias $alias -keyalg RSA -keysize 2048 -validity 10000 `
        -dname "CN=GermanBoost, O=GermanBoost, C=US"
}

# Write keystore.properties (git-ignored), asking for the password without echoing it.
$sec = Read-Host "Re-enter the keystore password to save it in keystore.properties (local file only)" -AsSecureString
$plain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
@"
storeFile=$ks
storePassword=$plain
keyAlias=$alias
keyPassword=$plain
"@ | Set-Content -Encoding ascii keystore.properties

Write-Host ""
Write-Host "SHA-256 fingerprint of your upload key (add it to ../.well-known/assetlinks.json):" -ForegroundColor Cyan
keytool -list -v -keystore $ks -alias $alias -storepass $plain | Select-String "SHA256:"
