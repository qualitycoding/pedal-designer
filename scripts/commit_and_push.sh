#!/bin/bash
# usage: commit.sh "message"
set -e
cd /home/claude/pedal-designer
git add -A
git -c user.email=noreply@anthropic.com -c user.name=Claude commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_015ToSKsX6fFc2g9DJrGpcPR"
for i in 1 2 3; do if git -c push.negotiate=true push -q origin HEAD 2>/tmp/push.err; then break; fi; sleep $((i*5)); done
L=$(git rev-parse HEAD); R=$(git ls-remote origin refs/heads/$(git branch --show-current) | cut -f1)
if [ "$L" != "$R" ]; then echo "MISMATCH local $L remote $R"; cat /tmp/push.err; exit 1; fi
echo "pushed $L"
