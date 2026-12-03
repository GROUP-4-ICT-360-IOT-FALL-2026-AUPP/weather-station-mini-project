import asyncio
import micropython
from machine import Pin
import time

MIN_PULSE_MS = 50
MAX_PULSE_MS = 5000

pulse_count = 0

hall_effect_pin = Pin(4, Pin.IN)

def irq_handler(pin):
    global pulse_count
    pulse_count += 1

async def logger():
    global pulse_count

    while True:
        print("count:", pulse_count)
        await asyncio.sleep_ms(100)

async def main():
    hall_effect_pin.irq(
        handler=irq_handler,
        trigger=Pin.IRQ_FALLING
    )

    await logger()

asyncio.run(main())
