import asyncio
from machine import ADC, Pin
import time

PERIOD_MS = 1
PIN = 4
THRESHOLD_VALUE = 20000
# if the anemoemter haven't moved in more than 5 seconds, set the speed to be 0 (because otherwise, the wind speed might be stuck at stale data)
TIMEOUT = 5

def get_wind_speed(time_elapsed):
    # so time_elapsed is the time taken for the anemometer to move 120 deg
    # wind speed is measured in m/s
    return 1.75*(1 / (3*time_elapsed))


async def main(states):
    last_pulse = time.time_ns()
    adc = ADC(Pin(PIN, Pin.IN))
    last_value = adc.read_u16()
    current_value = adc.read_u16()
    while True:
        last_value = current_value
        current_value = adc.read_u16()
        falling = (not last_value < THRESHOLD_VALUE) and (current_value < THRESHOLD_VALUE)
        if falling:
            print("[anemoemter] falling!")
            # if there's a pulse, then 
            time_elapsed = time.time_ns() - last_pulse
            wind_speed = get_wind_speed(time_elapsed/1e9)
            states["anemometer"] = wind_speed
            last_pulse = time.time_ns()

        if time.time_ns() - last_pulse > TIMEOUT*1e9:
            states["anemometer"] = 0

        await asyncio.sleep_ms(PERIOD_MS)
