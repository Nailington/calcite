until test -f done; do sleep 2; done
sleep 10
export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
for k in nightly vanilla; do
  echo "$k start $(uptime)" >> host.log
  ./py -u run.py $k > $k.log 2>&1 && touch $k/valid
  echo "$k exit $?" >> rest.status
  echo "$k end $(uptime)" >> host.log
  sleep 10
done
touch rest.done
