from machine import Pin, ADC
import time
import asyncio

THRESHOLD_VALUE = 20_000

led_pin = Pin(2, Pin.OUT)
adc = ADC(Pin(32))

async def toggle_led():
    while True:
        led_pin.toggle()
        await asyncio.sleep_ms(1000)

async def log():
    count = 0
    lastValue = adc.read_u16()
    currentValue = adc.read_u16()
    while True:
        # we do a falling edge detector
        lastValue = currentValue
        currentValue = adc.read_u16()
        falling = (not lastValue < THRESHOLD_VALUE) and (currentValue < THRESHOLD_VALUE)
        if falling:
            count += 1
        print(count)
        await asyncio.sleep_ms(1)

async def main():
    await asyncio.gather(
        toggle_led(),
        log()
    )

asyncio.run(main())
