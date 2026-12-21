C=7338ddb4683a620c534c4803b7c29dc091949131
mkdir -p "$RUNNER_TEMP/p" && cd "$RUNNER_TEMP/p" || exit 1
curl -sL https://github.com/searxng/searxng/archive/$C.tar.gz -o s.tgz
mkdir src && tar xzf s.tgz -C src --strip-components=1 searxng-$C/searx searxng-$C/requirements.txt
ls src
time uv venv --python 3.13 venv
[ -d venv/Scripts ] && PY=venv/Scripts/python.exe || PY=venv/bin/python
time uv pip install -q --python $PY --exclude-newer 2026-12-21T00:00:00Z -r src/requirements.txt
PORT=18888
cat > s.yml <<S
{"use_default_settings": true, "server": {"bind_address": "127.0.0.1", "port": $PORT, "secret_key": "$(openssl rand -hex 16)", "limiter": false}, "search": {"formats": ["html", "json"]}, "valkey": {"url": false}, "engines": [{"name": "radio browser", "inactive": true}, {"name": "yahoo", "disabled": false}]}
S
export SEARXNG_SETTINGS_PATH="$PWD/s.yml"
case "$RUNNER_OS" in Windows) SEARXNG_SETTINGS_PATH=$(cygpath -w "$PWD/s.yml"); export SEARXNG_SETTINGS_PATH;; esac
PYABS="$PWD/$PY"
echo "=== start with no stand-in"
(cd src && timeout 60 "$PYABS" -m searx.webapp 2>&1 | tail -5) &
P=$!
for i in $(seq 40); do sleep 1; curl -s -o /dev/null http://127.0.0.1:$PORT/config && break; kill -0 $P 2>/dev/null || break; done
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:$PORT/config
wait $P
echo "=== start with the stand-in"
mkdir standin; echo '"""A stand-in."""' > standin/pwd.py
SP="$PWD/standin"; [ "$RUNNER_OS" = Windows ] && SP=$(cygpath -w "$SP")
for utf in 0 1; do
  (cd src && PYTHONUTF8=$utf PYTHONPATH="$SP" timeout 100 "$PYABS" -m searx.webapp > ../log$utf 2>&1) &
  P=$!
  S=$(date +%s)
  for i in $(seq 60); do sleep 1; curl -s -o /dev/null http://127.0.0.1:$PORT/config && break; done
  echo "utf8=$utf ready after $(( $(date +%s) - S )) s"
  curl -s http://127.0.0.1:$PORT/config | head -c 200; echo
  for q in "q=Doctor+Who+missing+episodes" "q=lost+media&language=ja-JP" "q=lost+media&categories=images" "q=lost+media&categories=videos"; do
    curl -s -m 40 -D h "http://127.0.0.1:$PORT/search?format=json&$q" -o out.json; grep -i server-timing h
    "$PYABS" -X utf8 -c "import json;d=json.load(open('out.json',encoding='utf-8'));print(len(d['results']),[r['url'] for r in d['results'][:3]],d['unresponsive_engines'])"
  done
  echo "--- log"; tail -40 log$utf
  if [ "$RUNNER_OS" = Windows ]; then netstat -ano | grep ":$PORT" ; tasklist | grep -i python; fi
  wait $P
done
