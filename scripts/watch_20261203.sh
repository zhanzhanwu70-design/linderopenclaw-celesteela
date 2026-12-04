#!/bin/bash
cd /home/amr/.openclaw/workspace-celesteela
REF=$(sha256sum memory/ptcgp_raw_20261202_std_comb.html | cut -c1-16)
echo "ref=$REF start=$(date +%T)"
for i in $(seq 1 60); do
  NEW=$(python3 - <<'PY'
import urllib.request,hashlib
u='https://play.limitlesstcg.com/decks?game=pocket&format=standard&combine=1'
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
try:
    b=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40).read()
    print(hashlib.sha256(b).hexdigest()[:16])
except Exception as e:
    print('ERR')
PY
)
  if [ "$NEW" != "$REF" ] && [ "$NEW" != "ERR" ]; then
    echo "CHANGED at $(date +%T) sha=$NEW"
    python3 scripts/meta_fetch_parse.py 20261203
    echo "DONE $(date +%T)"
    exit 0
  fi
  sleep 30
done
echo "TIMEOUT no change"
