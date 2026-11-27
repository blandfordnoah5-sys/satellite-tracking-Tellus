### Code To Capture TLE Data from Celestrak
# Author: Noah Blandford
# Date: 11/27/2026

### Imports ###
from skyfield.api import load
from skyfield.iokit import parse_tle_file
from skyfield.api import wgs84

### Download TLE Data ###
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


### Indexing Satellites ###
by_name = {sat.name: sat for sat in satellites}
satellite = by_name['ISS (ZARYA)']
print(satellite)

### Pass Prediction ###
houghton = wgs84.latlon(+47.1123332, -88.5470377) # Houghton, MI
t0 = ts.utc(2026, 11, 27)
t1 = ts.utc(2026, 11, 28)
t, events = satellite.find_events(houghton, t0, t1, altitude_degrees=30.0)
event_names = ('rise above 30°', 'culminate', 'set below 30°')
for ti, event in zip(t, events):
    name = event_names[event]
    print(ti.utc_strftime('%Y %b %d %H:%M:%S'), name)

