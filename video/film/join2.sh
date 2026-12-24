# join.sh <plates> <out.mp4> <height>   composes in 4 parallel parts, then adds the soundtrack
cd /tmp/claude-0/s/523143759794/scratchpad; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; rm -f part_*.mp4; P=()
for i in 0 1 2 3; do venv/bin/python film/comp2.py $1 part_$i.mp4 $((i*450)) $((i*450+450)) $3 & P+=($!); done
for p in ${P[@]}; do wait $p || { echo COMP_FAILED; exit 1; }; done
printf "file 'part_%d.mp4'\n" 0 1 2 3 > parts.txt; ffmpeg -v error -y -f concat -safe 0 -i parts.txt -i mix2.wav -c:v copy -c:a aac -b:a 320k -t 60 -movflags +faststart $2 && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of compact $2
