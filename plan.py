"""Optional topocentric, near-surface estimate. No radio or internet required."""
import argparse
from datetime import datetime, timezone
import ephem

def estimate(utc, lat, lon):
    observer = ephem.Observer()
    observer.lat, observer.lon = str(float(lat)), str(float(lon))
    observer.pressure = 0
    observer.date = utc.astimezone(timezone.utc).replace(tzinfo=None)
    moon = ephem.Moon(observer)
    centre = float(moon.earth_distance) * 149597870.7
    return centre, 2 * (centre - 1737.4) / 299792.458, float(moon.alt) * 180 / ephem.pi

if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--time', default='2026-12-29T01:00:00+05:00')
    arg.add_argument('--lat', type=float, default=34.01)
    arg.add_argument('--lon', type=float, default=71.52)
    a = arg.parse_args()
    when = datetime.fromisoformat(a.time)
    if when.tzinfo is None:
        arg.error('Use an explicit UTC offset.')
    distance, delay, altitude = estimate(when, a.lat, a.lon)
    print(f'Moon centre {distance:.0f} km | elevation {altitude:.1f} deg | approximate round trip {delay:.4f} s')
    if altitude <= 0:
        print('Moon below geometric horizon.')
