export LD_LIBRARY_PATH=/run/current-system/sw/share/nix-ld/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
unset CALCITE_WASMTIME
sleep 10
nixok=0; nightlyok=0
one() { # dir kind
  mkdir $1; cp -P py $1/
  if [ $2 = profile ]; then cp nix/run.py $1/; readlink -f "$(command -v calcite)" > $1/binary.txt; else cp run.py $1/; ln -s ../bin $1/bin; fi
  ( cd $1; ( while :; do echo "$(date +%T) $(cut -d' ' -f1-3 /proc/loadavg) $(head -1 /proc/stat)"; sleep 5; done ) > load.txt & m=$!
    ./py -u run.py $2 > $2.log 2>&1 && touch $2/valid; echo "$1 exit $?" >> ../rest.status; kill $m )
  test -f $1/$2/valid && ./py hostcheck.py $1 $2 $2.log >> check.log 2>&1
}
for n in 3 4 5; do
  if [ $nixok = 0 ]; then one nix$n profile && nixok=1; sleep 10; fi
  if [ $nightlyok = 0 ]; then one nightly$n nightly && nightlyok=1; sleep 10; fi
done
echo "nixok=$nixok nightlyok=$nightlyok" >> check.log
touch retry.done
