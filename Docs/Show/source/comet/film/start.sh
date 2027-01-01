#!/bin/zsh
S=/private/tmp/claude-502/s/858970565733/scratchpad/film; cd $S; rm -f jobs/*
FILM_ROOT=$S nohup /Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath $S -executeMethod Film.Run -logFile $S/unity.log > /dev/null 2>&1 &
for i in {1..600}; do [ -f jobs/ready ] && { grep "FILM ready" unity.log; exit; }; grep -q "error CS" unity.log 2>/dev/null && { grep "error CS" unity.log | sort -u | head; exit; }; sleep .2; done; tail -5 unity.log
