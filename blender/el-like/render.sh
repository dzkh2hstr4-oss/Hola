cd /root/work
for i in 0 1; do (until bl/bin/python full.py $i 2 2 > fl$i.log 2>&1; do sleep 2; done) & done; wait; ls fr | grep -vc tmp
