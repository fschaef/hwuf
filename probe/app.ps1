using module ./hwut_runner.psm1
$a = { Out-Py 'line 1'; Start-Sleep -Seconds 2; Out-Py 'line 2' }
[HwutRunner]::new(@{ argv = @($PSCommandPath) + $args; title = 'probe;'; choice_map = @{ a = $a } }).Run()
