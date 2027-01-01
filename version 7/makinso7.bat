<# : Makinso 7.0
@echo off
set "SELF=%~f0"
set "MAKFILE=%~1"
if "%~1"=="" set "MAKFILE=%~dp0demo7.mak"
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (Get-Content -LiteralPath $env:SELF -Raw)"
pause
exit /b
#>
Write-Host 'Makinso 7.0'
$vars=@{}; $cmds=@{}; $scenes=@{}; $lists=@{}; $page=New-Object System.Collections.ArrayList
$script:next=$null; $script:done=$false; $script:i=0
if (-not (Test-Path -LiteralPath $env:MAKFILE)) { Write-Host "File not found: $env:MAKFILE"; return }
$folder = Split-Path -Parent (Resolve-Path -LiteralPath $env:MAKFILE).Path
$lines = @(Get-Content -LiteralPath $env:MAKFILE | ForEach-Object { $_.Trim() } | Where-Object { $_ -and -not $_.StartsWith('#') })

function Read-Block {
  $list=@()
  while ($script:i -lt $lines.Count) {
    $l=$lines[$script:i]; $script:i++
    if ($l -eq ')') { return ,$list }
    if ($l.EndsWith(' (')) { $h=$l.Substring(0,$l.Length-2); $list += @{ head=$h; body=(Read-Block) } }
    else { $list += @{ head=$l; body=$null } }
  }
  return ,$list
}
function Fill($t) { foreach ($k in @($vars.Keys)) { $t=$t.Replace("{$k}",[string]$vars[$k]) }; return $t }
function Calc($e) {
  $e=(Fill $e)
  foreach ($k in @($vars.Keys | Sort-Object Length -Descending)) {
    if ([string]$vars[$k] -match '^-?\d+(\.\d+)?$') { $e=[regex]::Replace($e,"\b$k\b(?!\()","($($vars[$k]))") }
  }
  $e=[regex]::Replace($e,'\bpi\b','3.14159265358979')
  $names='abs|sqrt|pow|round|floor|ceiling|min|max|sin|cos|tan|asin|acos|atan|log|log10|exp|sign|truncate'
  # only numbers, operators and the math names above are allowed
  if ([regex]::Replace($e,"\b($names)\(",'(') -notmatch '^[0-9\.\+\-\*/%\(\), ]+$') { throw "bad math: $e" }
  $e=[regex]::Replace($e,"\b($names)\(",'[math]::$1(')
  return (Invoke-Expression $e)
}
function Test-Cond($c) {
  if ($c -notmatch '^(\w+) (==|!=|<=|>=|<|>|has) "?(.*?)"?$') { throw "bad condition: $c" }
  $v=[string]$vars[$matches[1]]; $op=$matches[2]; $w=[string](Fill $matches[3])
  switch ($op) {
    '==' { return $v -eq $w } '!=' { return $v -ne $w }
    '<' { return [double]$v -lt [double]$w } '>' { return [double]$v -gt [double]$w }
    '<=' { return [double]$v -le [double]$w } '>=' { return [double]$v -ge [double]$w }
    'has' { return $v.ToLower().Contains($w.ToLower()) }
  }
}
function SafePath($f) { if ($f -notmatch '^[\w\-]+\.(txt|html)$') { throw "only name.txt or name.html allowed" }; return (Join-Path $folder $f) }
function Enc($t) { return [System.Net.WebUtility]::HtmlEncode((Fill $t)) }

function Run($block) {
  $last=$true
  foreach ($s in $block) {
    if ($script:done -or $script:next) { return }
    $h=$s.head
    if ($h -match '^(say|print)\("(.*)"\)$') { Write-Host (Fill $matches[2]) }
    elseif ($h -match '^ask\((\w+), "(.*)"\)$') { $n=$matches[1]; $vars[$n]=([string](Read-Host (Fill $matches[2]))).Trim() }
    elseif ($h -match '^set\((\w+), "(.*)"\)$') { $vars[$matches[1]]=Fill $matches[2] }
    elseif ($h -match '^set\((\w+), (.*)\)$') { $vars[$matches[1]]=Fill $matches[2] }
    elseif ($h -match '^calc\((\w+), (.*)\)$') { $n=$matches[1]; $vars[$n]=Calc $matches[2] }
    elseif ($h -match '^(add|sub|mul|div)\((\w+), (.*)\)$') {
      $op=$matches[1]; $n=$matches[2]; $x=[double](Calc $matches[3]); $a=[double]$vars[$n]
      $vars[$n]= switch ($op) { 'add' {$a+$x} 'sub' {$a-$x} 'mul' {$a*$x} 'div' {$a/$x} }
    }
    elseif ($h -match '^random\((\w+), (-?\d+), (-?\d+)\)$') { $vars[$matches[1]]=Get-Random -Minimum ([int]$matches[2]) -Maximum ([int]$matches[3]+1) }
    elseif ($h -match '^(upper|lower|length|reverse)\((\w+)\)$') {
      $op=$matches[1]; $n=$matches[2]; $t=[string]$vars[$n]
      if ($op -eq 'upper') { $vars[$n]=$t.ToUpper() } elseif ($op -eq 'lower') { $vars[$n]=$t.ToLower() }
      elseif ($op -eq 'length') { $vars[$n]=$t.Length } else { $c=$t.ToCharArray(); [array]::Reverse($c); $vars[$n]=-join $c }
    }
    elseif ($h -match '^replace\((\w+), "(.*)", "(.*)"\)$') { $vars[$matches[1]]=([string]$vars[$matches[1]]).Replace($matches[2],$matches[3]) }
    elseif ($h -match '^list\((\w+)\)$') { $lists[$matches[1]]=New-Object System.Collections.ArrayList }
    elseif ($h -match '^push\((\w+), "(.*)"\)$') { [void]$lists[$matches[1]].Add((Fill $matches[2])) }
    elseif ($h -match '^pick\((\w+), (\w+)\)$') { $vars[$matches[1]]=$lists[$matches[2]] | Get-Random }
    elseif ($h -match '^item\((\w+), (\w+), (.*)\)$') { $n=$matches[1]; $l=$matches[2]; $vars[$n]=$lists[$l][[int](Calc $matches[3])-1] }
    elseif ($h -match '^count\((\w+), (\w+)\)$') { $vars[$matches[1]]=$lists[$matches[2]].Count }
    elseif ($h -match '^sort\((\w+)\)$') { $lists[$matches[1]].Sort() }
    elseif ($h -match '^if\((.*)\)$') { $last=Test-Cond $matches[1]; if ($last) { Run $s.body } }
    elseif ($h -eq 'else') { if (-not $last) { Run $s.body } }
    elseif ($h -match '^repeat\((.*)\)$') { $t=[int](Calc $matches[1]); for ($r=1; $r -le $t -and -not ($script:done -or $script:next); $r++) { $vars['i']=$r; Run $s.body } }
    elseif ($h -match '^while\((.*)\)$') { $c=$matches[1]; $g=0; while ((Test-Cond $c) -and -not ($script:done -or $script:next)) { Run $s.body; if (++$g -ge 100000) { throw "endless loop" } } }
    elseif ($h -match '^each\((\w+), (\w+)\)$') { $n=$matches[1]; foreach ($x in @($lists[$matches[2]])) { $vars[$n]=$x; Run $s.body } }
    elseif ($h -eq 'clear()') { Clear-Host }
    elseif ($h -match '^wait\((\d+)\)$') { Start-Sleep -Seconds ([int]$matches[1]) }
    elseif ($h -match '^color\((\w+)\)$') { $Host.UI.RawUI.ForegroundColor=$matches[1] }
    elseif ($h -eq 'beep()') { [console]::beep(800,200) }
    elseif ($h -match '^(time|date)\((\w+)\)$') { $f= if ($matches[1] -eq 'time') {'HH:mm'} else {'dd.MM.yyyy'}; $vars[$matches[2]]=Get-Date -Format $f }
    elseif ($h -match '^save\((\w+), "(.*)"\)$') { $n=$matches[1]; Set-Content -LiteralPath (SafePath $matches[2]) -Value $vars[$n] -Encoding UTF8 }
    elseif ($h -match '^load\((\w+), "(.*)"\)$') { $n=$matches[1]; $p=SafePath $matches[2]; if (Test-Path -LiteralPath $p) { $vars[$n]=Get-Content -LiteralPath $p -Raw -Encoding UTF8; $vars[$n]=([string]$vars[$n]).Trim() } }
    elseif ($h -match '^(heading|text|button)\("(.*)"\)$') {
      $tag=@{heading='h1';text='p';button='button'}[$matches[1]]; [void]$page.Add("<$tag>$(Enc $matches[2])</$tag>") }
    elseif ($h -match '^website\("(.*)"\)$') { Set-Content -LiteralPath (SafePath $matches[1]) -Value (@('<!doctype html><meta charset="utf-8"><body style="font-family:sans-serif">')+$page) -Encoding UTF8 }
    elseif ($h -match '^goto\((\w+)\)$') { $script:next=$matches[1] }
    elseif ($h -eq 'stop()') { $script:done=$true }
    elseif ($h -match '^(\w+)\(\)$' -and $cmds.ContainsKey($matches[1])) {
      foreach ($b in $cmds[$matches[1]]) { if ($b.head -match '^output = "(.*)"$') { Write-Host (Fill $matches[1]) } else { Run @($b) } }
    }
    else { throw "unknown line: $h" }
  }
}

try {
  $main=@()
  foreach ($s in (Read-Block)) {
    if ($s.head -match '^scene\((\w+)\)$') { $scenes[$matches[1]]=$s.body }
    elseif ($s.head -match '^command (\w+)$') {
      $n=$matches[1]
      if ($s.body.Count -lt 1) { throw "command $n needs something it does" }
      $cmds[$n]=$s.body
    }
    else { $main += $s }
  }
  Run $main
  while ($script:next -and -not $script:done) {
    $n=$script:next; $script:next=$null
    if (-not $scenes.ContainsKey($n)) { throw "no scene $n" }
    Run $scenes[$n]
  }
} catch { Write-Host "Mak error: $($_.Exception.Message)" -ForegroundColor Red }
