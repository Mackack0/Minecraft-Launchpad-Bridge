import launchpad_py as launchpad 

# Use the appropriate class for your device
# launchpad.Launchpad() for the original Mini
# launchpad.LaunchpadMiniMk3() for the Mini Mk3

lp = launchpad.Launchpad() 

def main_grid():
    lp.Reset()
    print("\n\nStarting LED Color test (Values 0 - 100)...")
    print("For each value, type what you see and press Enter.")
    print ('To stop the LED Color test just write "STOP" and it will automaticly save the progress and stop the testing.')
    lights = open("Lights.txt", "w")
    with lights:
        for l in range (101):
            allLeds = [l] * 64
            lp.LedCtrlRawRapid(allLeds)

            print(f"Currently testing value: {l} ")
            seen = input("What do you see? ")
            if (seen == "STOP"):
                lp.Reset()
                break
            else: 
                lights.write(f"Value {l}:  {seen} \n")
                lp.Reset()

        print('\nLED test complete, saving results in "Lights.txt"')
    
    print("Reseting LEDs")
    lp.Reset()



# Checks the connection to the device
def check_connection():
    connected = False
    if lp.Open(): 
        print("\nLaunchpad is connected.")
        connected = True
        return connected

    else:
        print("Launchpad connection failed.\nIs it plugged in?")
        return connected

def main():
    is_connected = check_connection()

    if not is_connected:
        return

    lp.LedCtrlXY(3, 4, 1, 1) # Set led at position (3,4) to amber color with low brightness
    input("\tPress Enter to change all leds to red...")
    lp.Reset()

    allLeds = [3] * 80 # Set all LEDs to a specific color - I still need to figure out the color codes but i do know that the *80 means it turns on all 80 lights
    lp.LedCtrlRawRapid(allLeds)
    input("\tPress Enter to reset...")

    main_grid()

    # Reset/clear all lights on the Launchpad
    lp.Reset()
    lp.Close()

if __name__ == '__main__':
    main()