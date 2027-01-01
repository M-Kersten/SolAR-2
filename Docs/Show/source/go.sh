#!/bin/zsh
# go.sh nl|en [SECTION...]: draws the sections (four at a time) and puts the film together
cd $HOME/SolARShow/edit; l=$1; shift; [ $# = 0 ] && set -- s4 green sock s5 s8 title end s2 s1 s3 s9
printf '%s\n' $@ | xargs -P 4 -I{} python3 edit.py $l {} 2>&1 | grep -v -i "broken pipe\|repeated\|out#" ; python3 mix.py $l
