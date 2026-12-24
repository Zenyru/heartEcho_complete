# render2.sh <dir> <res%> <samples> <step>   resumable
cd /tmp/claude-0/s/523143759794/scratchpad; for try in 1 2 3 4; do venv/bin/python -u film/shots2.py $2 $3 $1 $4 >> $1.log 2>&1 && { echo ALLDONE >> $1.log; exit 0; }; echo RETRY >> $1.log; done; exit 1
