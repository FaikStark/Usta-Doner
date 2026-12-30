# Model ve onizleme araclari
- tex.py / pbr.py: kaplamalar ve PBR malzemeleri
- cars.py, city.py: modeller; gen.py: prosedurel mahalle
- render.py (+ raster.c), env.py, particles.py: onizleme cizici, lens, parcaciklar
- shots.py: `gcc -O3 -shared -fPIC raster.c -o raster.so -lm && python3 shots.py otopark sokak doner sehir video`
- export.py: modelleri Assets/Resources icine yazar
