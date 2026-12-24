#!/bin/bash
# Fetch the upstream benchmark code at the versions used here.   ./setup.sh [apex-agents|apex-agents-pro|revenuebench|automationbench ...]
set -e
cd "$(dirname "$0")"
get() { # folder, repo, commit
  [ -d "$1/.git" ] && { echo "$1 already there"; return; }
  git init -q "$1" && git -C "$1" fetch -q --depth 1 "$2" "$3" && git -C "$1" checkout -q FETCH_HEAD && echo "$1 ready"
}
for b in ${@:-apex-agents apex-agents-pro revenuebench automationbench}; do
  case $b in
    apex-agents)     get apex-agents/archipelago https://github.com/Mercor-Intelligence/archipelago.git 888cfeef61d2b2244e9db2abd33d4241aa155c85 ;;
    apex-agents-pro) # tasks and agent; Git LFS files only for the tasks in tasks.txt
                     [ -d apex-agents-pro/dataset/.git ] && { echo "apex-agents-pro/dataset already there"; continue; }
                     git init -q apex-agents-pro/dataset; ( cd apex-agents-pro/dataset; git lfs install --local --skip-smudge >/dev/null
                       git remote add origin https://huggingface.co/datasets/mercor/apex-agents-pro; git fetch -q --depth 1 origin bf0de4575ba21dd0e51eeac45e23d194b9fc9012
                       GIT_LFS_SKIP_SMUDGE=1 git checkout -q FETCH_HEAD; I=$(sed 's#$#/**#' ../tasks.txt | paste -sd, -); git lfs fetch origin FETCH_HEAD --include="$I"; git lfs checkout >/dev/null 2>&1 ) && echo "apex-agents-pro/dataset ready" ;;
    revenuebench)    get revenuebench/RevBench https://github.com/snorkel-ai/RevBench.git 12742c0bb9923315504916745fda53a1b8de2942 ;;
    automationbench) get automationbench/AutomationBench https://github.com/zapier/AutomationBench.git e1d85becb7390225abee492e154712c9a2566098 ;;
    *) echo "unknown benchmark: $b"; exit 1 ;;
  esac
done
