#!/bin/env python

# pip install reverse_geocoder

import reverse_geocoder as rg


def get_city(lat, long):
    return rg.search((lat, long), verbose=False)


if __name__ == '__main__':
    print(get_city(45, 10))              # 1. Italy (near Verona/Brescia)
    print(get_city(40.7128, -74.0060))   # 2. New York City, USA
    print(get_city(51.5074, -0.1278))    # 3. London, UK
    print(get_city(48.8566, 2.3522))     # 4. Paris, France
    print(get_city(35.6895, 139.6917))   # 5. Tokyo, Japan
    print(get_city(55.7558, 37.6173))    # 6. Moscow, Russia
    print(get_city(-33.8688, 151.2093))  # 7. Sydney, Australia
    print(get_city(19.0760, 72.8777))    # 8. Mumbai, India
    print(get_city(-23.5505, -46.6333))  # 9. São Paulo, Brazil
    print(get_city(30.0444, 31.2357))    # 10. Cairo, Egypt
