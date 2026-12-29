require 'yaml'
w = YAML.safe_load(File.read('../../.github/workflows/aniwan-sm75.yml'))
j = w.fetch('jobs').fetch('compile')
raise unless w.fetch('on').fetch('workflow_dispatch').fetch('inputs').fetch('retain_bundle')['default'] == false && w.fetch('permissions') == {'contents'=>'read'}
raise unless j['runs-on'] == 'ubuntu-24.04' && j['timeout-minutes'] < 360 && j['if'].include?('repository.private == false')
raise unless j.fetch('steps').map{|s| s['uses']}.compact.all?{|a| a.match?(/\Aactions\/(checkout|upload-artifact)@[a-f0-9]{40}\z/)}
raise unless j['steps'].last['with']['retention-days'] == 1 && j['steps'].last['if'] == 'inputs.retain_bundle'
raise unless j['steps'][1]['working-directory'] == 'colab/t4-v1'
puts 'Workflow YAML and public runner constraints passed'
