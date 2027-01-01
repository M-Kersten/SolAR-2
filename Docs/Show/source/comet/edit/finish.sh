#!/bin/zsh
# waits until every piece is filmed, then makes both films; gives up after two hours
cd /private/tmp/claude-502/s/858970565733/scratchpad/edit; mkdir -p "/Users/merijn.kersten/Movies/Wubbos-Werelden-komeet"
for l in nl en; do
  n=0; while [ $(ls ../film/final/${l}_*.ok 2>/dev/null | wc -l) -lt 9 ]; do sleep 5; n=$((n+1)); [ $n -gt 1440 ] && { echo "$l: filming did not finish"; exit 1; }; done
  python3 cutit.py $l && cp film_$l.mp4 "/Users/merijn.kersten/Movies/Wubbos-Werelden-komeet/Wubbo-komeet-$l.mp4" && cp film_$l.srt "/Users/merijn.kersten/Movies/Wubbos-Werelden-komeet/Wubbo-komeet-$l.srt" && echo "$l copied"
  ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 film_$l.mp4
  ffmpeg -hide_banner -nostats -i film_$l.mp4 -af ebur128=peak=true:framelog=quiet -vn -f null - 2>&1 | grep -E "I:|Peak:"
done
echo READY
