#!/bin/zsh
# job.sh name json   gives the renderer something to do and waits for the answer
cd /private/tmp/claude-502/s/858970565733/scratchpad/film; rm -f jobs/$1.done; print -r -- "$2" > jobs/$1.tmp; mv jobs/$1.tmp jobs/$1.json
for i in {1..1100}; do [ -f jobs/$1.done ] && { cat jobs/$1.done; echo; exit; }; sleep .1; done; echo "still busy"
