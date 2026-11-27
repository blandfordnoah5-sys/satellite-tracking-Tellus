### Code To Capture TLE Data from Celestrak
# Author: Noah Blandford
# Date: 11/27/2026

## Imports ##
from skyfield.api import load
from skyfield.iokit import parse_tle_file


max_days = 2
name = "stations.tle"

base = 'https://celestrak.org/NORAD/elements/gp.php'
url = base + '?GROUP=stations&FORMAT=tle'

if not load.exists(name) or load.days_old(name) > max_days:
    load.download(url, filename=name)


### Loading Satellite Elements ###
ts = load.timescale()

with load.open('stations.tle') as f:
    satellites = list(parse_tle_file(f, ts))

print('Loaded',len(satellites), 'satellites')


## Indexing Satellites ##
by_name = {sat.name: sat for sat in satellites}
satellite = by_name['ISS (ZARYA)']
print(satellite)