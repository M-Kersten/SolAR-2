#!/bin/zsh
# start.sh: my own copy only. Leaves Unity waiting for commands in stage/
S=$HOME/SolARShow; rm -f $S/stage/*.done $S/stage/*.log $S/stage/[0-9][0-9][0-9].txt $S/stage/ready
SOLAR_SHOW=$S/stage exec /Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath $S/proj -buildTarget Android -executeMethod ShowPlay.Run -logFile $S/logs/show.log </dev/null
