until test -f nix2.done; do sleep 2; done
sleep 10
cd nightly2
export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
echo "nightly2 start $(uptime)" >> ../host.log
( while :; do echo "$(date +%T) $(cut -d' ' -f1-3 /proc/loadavg) $(head -1 /proc/stat)"; sleep 5; done ) > load.txt & m=$!
./py -u run.py nightly > nightly.log 2>&1 && touch nightly/valid
echo "nightly2 exit $?" >> ../rest.status
kill $m
echo "nightly2 end $(uptime)" >> ../host.log
touch ../nightly2.done
