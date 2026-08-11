import machine
import bme280
import urequests
import time
import network
import ntptime
import socket

# global variables
solar_Vout = 0.0
solar_Vin = 0.0
battery_Vout = 0.0
battery_Vin = 0.0
R1_solar = 100000.0 # resistance in ohms for R1 in voltage divider that is for solar panel
R2_solar = 10000.0 # resistance in ohms for R2 in voltage divider that is for solar panel
R1_battery = 10000.0 # resistance in ohms for R1 in voltage divider that is for battery
R2_battery = 10000.0 # resistance in ohms for R2 in voltage divider that is for solar panel
solar_value = 0.0
battery_value = 0.0
ssid = '[YOUR_SSID_HERE]'
password = '[YOUR_PASSWORD_HERE]'

# function to connect to wifi network
# param [network] wlan is a network connection object
# this function will only try to connect up to 30 times
# returns the wlan object that is created
def connect(max_attempts = 30):
    wdt.feed()

    try:
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        wlan.connect(ssid, password)

    except Exception as e:
        print("Error setting up Wifi: ", e)
        return None

    attempts = 0
    
    while not wlan.isconnected() and attempts < max_attempts:
        print('Waiting for connection...')
        attempts += 1
        wdt.feed()
        time.sleep(1)
    
    if not wlan.isconnected():
        #raise OSError("Wifi failed to connect")
        print("Wifi failed to connect")
    
    return wlan

# function to synchronize the Pico's time zone with the local time zone
# this function will attempt to connect to an NTP server and get time zone information
# no return value
def sync_time_zone():
    wdt.feed()

    try:
        ntptime.settime()
        print("Time synchronized via NTP")
    except Exception as e:
        print("NTP sync failed: ", e)
    
# function to open a socket at [ip] on port 80
# parameter ip is the ip address of the Pico
# return value is the socket connection
def open_socket(ip):
    wdt.feed()
    address = (ip, 80)
    connection = socket.socket()
    connection.bind(address)
    connection.listen(1)
    
    return connection

# function to generate the webpage that Pico will serve
# parameter [double] temperature is temperature read by BME280
# parameter [double] pressure is pressure read by BME280
# parameter [double] humidity is humidity read by BME280
# parameter [double] solar_voltage is voltage of the solar panel
# parameter [double] battery_voltage is voltage of the battery
# parameter [string] command_status with output results of previously ran command
# returns the full HTML code of the webpage
def webpage(temperature, pressure, humidity, solar_voltage, battery_voltage, command_status):
    wdt.feed()
    html = f"""
        <!DOCTYPE html>
        <html>
            <head>
                <title>Pico Weather</title>
            </head>
            <body>
                <h2>HELPFULL COMMANDS:</h2>
                <ul>
                    <li>[URL]/getWeather ---> get measurements from BME 280</li>
                    <li>[URL]/getData ---> get all measurements (solar panel and battery voltages, BME280)</li>
                    <li>[URL]/sendData ---> get all measurements and make POST request to web server</li>
                    <li>[URL]/reboot --- > reboot the Pico</li>
                </ul>
                <br>
                <h2>COMMAND BUTTONS:</h2>
                <form action="./getWeather">
                    <input type="submit" value"Get Weather"/>
                </form>
                <form action="./getData">
                    <input type="submit" value"Get All Data"/>
                </form>
                <form action="./sendData">
                    <input type="submit" value"Send All Data"/>
                </form>
                <form action="./reboot">
                    <input type="submit" value"Reboot"/>
                </form>
                <br>
                <h2>ALL DATA</h2>
                <p>Temperature: {temperature} C</p>
                <p>Pressure: {pressure} hPa</p>
                <p>Humidity: {humidity} %</p>
                <p>Solar Panel Voltage: {solar_voltage} V</p>
                <p>Battery Voltage: {battery_voltage} V</p>
                <br>
                <h2>COMMAND OUTPUT:</h2>
                <p>%s</p>
                <br>
            </body>
        </html
        """
    
    return str(html)

# function that serves the webpage
# parameter connection is the socket that is created from the open_socket() function
# no return value
def serve(connection):
    wdt.feed()

    while True:
        client = connection.accept()[0]
        request = client.recv(1024)
        request = str(request)
        
        try:
            request = request.split()[1]
        except IndexError:
            pass
        
        if request == '/getWeather':
            # TO DO: get weahter data
            continue
        elif request == '/getData':
            # TO DO: get all data
            continue
        elif request == '/sendData':
            # TO DO: send all data
            continue
        elif request == 'reboot':
            # TO DO: reboot Pico
            continue
            
        html = webpage(temperature, pressure, humidity, solar_voltage, battery_voltage, command_status)
        client.send(html)
        client.close()

# function to retrieve values from BME 280
# param [BME280] bme is our BME280 sensor
# returns array containing formated temperature, pressure and humidity
def get_weather_data(bme):
    wdt.feed()

    # empty array to store temperature (C), pressure (hPa) and humidity (%)
    values = [0.0, 0.0, 0.0]
    
    temperature_avg = 0.0
    pressure_avg = 0.0
    humidity_avg = 0.0

    # get 20 readings for each parameter then calculate their average
    # save average to data dict
    print("reading values...")
    for i in range(1, 21):
        try:
            bme.read_compensated_data(result=values)

        except Exception as e:
            print("BME280 read error, skipping to next sample. Error: ", e)
            wdt.feed()
            continue

        temperature_avg += (values[0] / 100) # to get our decimal place
        pressure_avg += ((values[1] / 256) / 100) # to get hPa
        humidity_avg += (values[2] / 1024) # to get relative humidity %

        wdt.feed()
        time.sleep_ms(1000)

    temperature_final = temperature_avg / 20.0
    pressure_final = pressure_avg / 20.0
    humidity_final = humidity_avg / 20.0
    
    values[0] = temperature_final
    values[1] = pressure_final
    values[2] = humidity_final
    
    return values

# function to retrieve solar panel and battery voltages
# param [machine] solar_adc_pin is the pin that the solar panel output is connected to
# param [machine] battery_adc_pin is the pin that the battery output is connected to 
# returns array containing solar panel and battery voltage
def get_voltages(solar_adc_pin, battery_adc_pin):
    wdt.feed()
    values = [0.0, 0.0]
    
    # get voltage readings from solar panel
    solar_value = solar_adc_pin.read_u16()
    solar_Vout = (solar_value * 3.3) / 65535 # Pico 2 W has ADC resolution of 16 bits
    solar_Vin = solar_Vout * ((R1_solar + R2_solar) / R2_solar) # used to calculate what actual voltage is due to voltage divider

    # get voltage readings from battery
    battery_value = battery_adc_pin.read_u16()
    battery_Vout = (battery_value * 3.3) / 65535 # Pico 2 W has ADC resolution of 16 bits
    battery_Vin = battery_Vout * ((R1_battery + R2_battery) / R2_battery) # used to calculate what actual voltage is due to voltage divider
    
    values[0] = solar_Vin
    values[1] = battery_Vin
    
    return values
    
# function that sends POST request to default URL
# parameter [string] url is url of website we want to POST to
# parameter [dictionary] is a collection (array) of all values to POST to website
#     array must contain temperature, pressure, humidity, time, solar voltage and battery voltage
# returns HTTP status code response of the request
def POST_data(payload, url_post="[YOUR_ENDPOINT_HERE]", timeout=10):
    wdt.feed()
    response = None
    #old_timeout = socket.getdefaulttimeout()
    #socket.setdefaulttimeout(timeout)
    
    try:
        response = urequests.post(url=url_post, json=payload)
        response_code = response.status_code

    except Exception as e:
        print("POST failed: ", e)
        return -1
    
    finally:
        if response is not None:
            response.close()

        #socket.setdefaulttimeout(old_timeout)
    
    return response_code

# function to safely disconnect wifi
# param [WLAN] wlan is the network connection object
# no return
def disconnect(wlan):
    wdt.feed()

    if wlan is None:
        return

    wlan.disconnect() # disconnect wifi
    wlan.active(False) # turn wifi interface off
    wlan.deinit() # deinitialize wifi
    del wlan # delete reference to wlan object
    
# function to reboot Pico in case of emergency
# returns nothing
def reboot_pico():
    wdt.feed()
    machine.reset()

# function for managing lightsleep() with use of watchdog
# only need to use this for when we need to sleep for longer than the max watchdog time
# using lightsleep() reduces power consumption, sleep() or sleep_ms() just keeps MCU busy doing nothing
# param [int] total_sleep is total amount of time in ms that we want Pico to sleep
# param [WDT] wdt is our watchdog timer object
# param [int] chunk_ms is how long our lightsleep() will be before it wakes up to feed watchdog, defaults to 3000 ms
# returns nothing
def sleep_with_watchdog(total_sleep, wdt, chunk_ms=2000):
    current_sleep = 0

    while current_sleep < total_sleep:
        machine.lightsleep(chunk_ms)
        wdt.feed()
        current_sleep += chunk_ms
    
######### INITIALIZATIONS ##########
# initialize watchdog timer
# set timeout to 8 seconds (8000 ms), max is ~8.388 seconds on RP2350
# feed timer for first time
wdt = machine.WDT(timeout=8000)
wdt.feed()

# initialize our ADC pins
solar_adc_pin = machine.ADC(26) # GPIO pin 26 = ADC0
battery_adc_pin = machine.ADC(27) # GPIO pin 27 = ADC1

# initialize BME280
# machine.Pin numbers correspond to the GPIO number written on the physical Pico 2 W board
i2c = machine.I2C(scl=machine.Pin(5), sda=machine.Pin(4))
bme = None

while bme is None:
    try:
        bme = bme280.BME280(i2c=i2c)

    except Exception as e:
        print("Failed to initialize BME280, retrying in 2 minutes. Error: ", e)
        wdt.feed()
        sleep_with_watchdog(60000 * 2, wdt)

######### MAIN PROGRAM LOOP ##########
while True:
    wdt.feed()
    wlan = None

    try:
        # connect to network
        wlan = connect()
        wdt.feed()

        # check if we successfully connected to Wifi
        if wlan.isconnected():
            ip = wlan.ifconfig()[0]
            print(f'Connected! IP: {ip}')
        else:
            print("sleeping for 5 minutes then rebooting...")
            sleep_with_watchdog(60000 * 5, wdt)
            reboot_pico()

        sync_time_zone()
        wdt.feed()

        # get BME280 data and voltage data
        weather_data = get_weather_data(bme)
        wdt.feed()
        voltage_data = get_voltages(solar_adc_pin, battery_adc_pin)
        wdt.feed()
    
        print("values: ")
        print(weather_data)
        print(voltage_data)

        # create payload and send POST request
        payload_data = {"temperature": weather_data[0], "pressure": weather_data[1], "humidity": weather_data[2], "time": time.time(), "solar_voltage": voltage_data[0], "battery_voltage": voltage_data[1]}
        status_code = POST_data(payload_data)
    
        print("HTTP status code of POST request: ")
        print(status_code)
        print("disconnecting wifi...")
        
    except Exception as e:
        print("Error in main loop: ", e)
        
    finally:
        try:       
            # disconnect Wifi before sleeping
            disconnect(wlan)
            print("sleeping for 5 minutes...")
    
            # sleep for 5 minutes
            sleep_with_watchdog(60000 * 5, wdt)
            
        except Exception as e:
            print("Error disconnecting from Wifi: ", e)
            print("rebooting...")
            reboot_pico()
