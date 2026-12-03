import asyncio
from machine import Pin

# we use the number of counts in 5 seconds to measure the windspeed
WIND_SPEED_UPDATE_PERIOD_MS = 5_000
DEBOUNCE_PERIOD_MS = 1

# debounce flag is used to coordinate the debouncer asyncio task
debounce_flag = asyncio.ThreadSafeFlag()

count = 0

PIN = 4
hall_effect_pin = Pin(PIN, Pin.IN)

def irq_handler(pin):
    pin.irq(handler=None)
    debounce_flag.set()

async def debouncer():
    global count

    while True:
        await debounce_flag.wait()
        await asyncio.sleep_ms(DEBOUNCE_PERIOD_MS)

        value = hall_effect_pin.value()

        if not value:
            # after it stabalizes, only count if it's truly a falling edge
            count += 1

        hall_effect_pin.irq(
            handler=irq_handler,
            trigger=Pin.IRQ_FALLING
        )

def get_wind_speed(count, time_elapsed):
    # so time_elapsed is the time taken for the anemometer to move 120 deg
    # wind speed is measured in m/s
    return 1.75*(count/ (3*time_elapsed))

async def main(states):
    global count

    hall_effect_pin.irq(
        handler=irq_handler,
        trigger=Pin.IRQ_FALLING
    )

    while True:
        await asyncio.sleep_ms(WIND_SPEED_UPDATE_PERIOD_MS)
        states["anemometer"] = get_wind_speed(count, WIND_SPEED_UPDATE_PERIOD_MS/1e3)
        # time elapsed is almost certainly approximately WIND_SPEED_UPDATE_PERIOD_MS
        print(f"[anemometer] n: {count}| windspeed: {states['anemometer']}")
        count = 0
