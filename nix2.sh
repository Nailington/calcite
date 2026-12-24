cd nix2
export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
readlink -f "$(command -v calcite)" > binary.txt
echo "nix2 start $(uptime)" >> ../host.log
( while :; do echo "$(date +%T) $(cut -d' ' -f1-3 /proc/loadavg) $(head -1 /proc/stat)"; sleep 5; done ) > load.txt & m=$!
./py -u run.py profile > profile.log 2>&1 && touch profile/valid
echo "nix2 exit $?" >> ../rest.status
kill $m
echo "nix2 end $(uptime)" >> ../host.log
touch ../nix2.done
