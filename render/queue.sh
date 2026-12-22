# renders everything, phones first; safe to restart
cd "$(dirname "$0")"; export LAXMI_TMP=${LAXMI_TMP:-/tmp}
r(){ timeout 7200 python3 "$@" 2>&1 | grep --line-buffered -vE 'CUEW|Saved|^$|Fra|INFO|glTF'; }
for i in 3 4 5 8 0 7 2 6 1; do r film.py $i p; done
for n in 0 1 2 3 4 5 6 7; do r packs.py ss$n; done; for b in k f s; do r packs.py t$b; done
for i in 3 4 5 8 0 7 2 6 1; do r film.py $i l; done; echo ALLDONE
