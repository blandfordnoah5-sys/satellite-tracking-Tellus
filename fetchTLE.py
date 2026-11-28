### Code To Capture TLE Data from Celestrak
# Author: Noah Blandford
# Date: 11/27/2026

### Imports ###
import numpy as np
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
search_start = ts.utc(2026, 11, 27)
search_end = ts.utc(2026, 11, 28)


t, events = satellite.find_events(houghton, search_start, search_end, altitude_degrees=30.0)
pass_start = t[0]
pass_end = t[2]
print(pass_start.utc_strftime(), pass_end.utc_strftime())
event_names = ('rise above 30°', 'culminate', 'set below 30°')
for ti, event in zip(t, events):
    name = event_names[event]
    print(ti.utc_strftime('%Y %b %d %H:%M:%S'), name)

## Predicting Satellite Elevation and Azimuth ##

# Build a time array #
dt = ts.linspace(pass_start, pass_end, 1000)
print(dt)

# Latitude, Longitude, and Height #
geocentric = satellite.at(dt)
print(geocentric.xyz.km)
lat, lon = wgs84.latlon_of(geocentric)
print('Latitude:',lat)
print('Longitude:',lon)

elevation_m = 254.7710261
subpoint = wgs84.latlon(lat.degrees, lon.degrees, elevation_m)

# Altitude, azimuth, and distance #
difference = satellite - houghton
topocentric = difference.at(dt)
alt, az, distance = topocentric.altaz()

print('Altitude:', alt)
print('Azimuth:', az)
print('Closest approach: {:.1f} km'.format(distance.km.min()))
print('Peak elevation: {:.1f} deg'.format(alt.degrees.max()))

# Plot Elevation vs Time #
import matplotlib.pyplot as plt

seconds = (dt.tt - dt.tt[0]) * 86400.0  # Convert to seconds

el_rate = np.diff(alt.degrees) / np.diff(seconds)
az_rate = np.diff(az.degrees) / np.diff(seconds)

print(el_rate)
print(az_rate)

plt.plot(seconds, alt.degrees)
plt.xlabel('Time since rise (seconds)')
plt.ylabel('Elevation (degrees)')
plt.title('ISS Pass Over Houghton, MI on 2026-11-27')
plt.grid(True)
plt.show()
plt.savefig('iss_pass_houghton_2026-11-27.png')

