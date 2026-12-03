from machine import Pin, ADC
import time

#pin = Pin(4, Pin.IN, Pin.PULL_DOWN)
pin = Pin(4, Pin.IN)

while True:
    print(f"digital: {pin.value()}")
    time.sleep(0.1)
