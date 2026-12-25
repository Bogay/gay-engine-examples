#!/bin/bash
# Passes each model given (a name in stallrow/models/) through the editor's Model tool:
# it is set as the tool's model, checked, pictured into out/, and saved, which writes
# models/<name>.yaml again and its meshes into assets/, as Save does.
#   stallrow/tools/bake.sh sprout kite        (GAY=path/to/gay to use another build)
cd "$(dirname "$0")/../.." || exit 1
for name in "$@"; do
  model=$(python3 -c "import yaml, json, sys; print(json.dumps(yaml.safe_load(open('stallrow/models/$name.yaml'))))") || exit 1
  "${GAY:-gay}" edit stallrow --cmd "[{cmd: model-set, model: $model}, {cmd: shot, out: out/stallrow-$name.png}, {cmd: model-save}]" || exit 1
done
