#!/bin/bash
# Installs what the builder and the tests in src/ need. The app itself needs nothing.
set -e
cd "$(dirname "$0")/src"
npm install --no-audit --no-fund --silent
need="numpy scipy shapely scikit-image opencv-python-headless embreex mapbox_earcut fast-simplification matplotlib"
python3 -c "import numpy, scipy, shapely, skimage, cv2, embreex, mapbox_earcut, fast_simplification, matplotlib" 2>/dev/null \
  || python3 -m pip install -q $need || python3 -m pip install -q --break-system-packages $need
cc -O3 -march=native -ffast-math -shared -fPIC -o geo_c/geo.so geo_c/geo.c -lm 2>/dev/null \
  || cc -O3 -ffast-math -shared -fPIC -o geo_c/geo.so geo_c/geo.c -lm
echo "ready"
