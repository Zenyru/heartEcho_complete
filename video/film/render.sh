# render.sh <dir> <res%> <samples> <step> [shots...]   resumable: finished frames are skipped
cd /tmp/claude-0/s/523143759794/scratchpad; D=$1 P=$2 N=$3 K=$4; shift 4
declare -A A=([night_wide]=0,138 [desk_macro]=138,246 [wake]=246,450 [explode]=450,900 [orb_wide]=900,1110 [orb_close]=1092,1320 [score]=1302,1542 [hero]=1542,1800)
for s in ${@:-night_wide desk_macro wake explode orb_wide orb_close score hero}; do for try in 1 2 3; do venv/bin/python -u film/shots.py $s $P $N $D/$s ${A[$s]},$K >> $D.log 2>&1 && break; echo "RETRY $s" >> $D.log; done; done; echo ALLDONE >> $D.log
