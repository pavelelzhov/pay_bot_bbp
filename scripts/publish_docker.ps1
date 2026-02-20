param([string]$Tag = 'latest')
$ErrorActionPreference = 'Stop'
docker build -t pay_bot_bbp:$Tag .
