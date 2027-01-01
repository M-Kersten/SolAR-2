#!/bin/zsh
# do.sh < commands: hands them to the running Unity and waits for the answer
S=$HOME/SolARShow/stage; setopt nullglob; a=($S/[0-9][0-9][0-9].txt); n=${#a}; f=$(printf %03d $((n+1))); cat > $S/$f.tmp; mv $S/$f.tmp $S/$f.txt
for i in {1..1100}; do [ -f $S/$f.done ] && break; pgrep -f "projectPath .*858970565733/scratchpad/proj" >/dev/null || { echo "Unity is gone"; exit 1; }; sleep .1; done; [ -f $S/$f.done ] || echo "still running: $f"; cat $S/$f.log 2>/dev/null
