import launchpad_py as launchpad 

# Use the appropriate class for your device
# launchpad.Launchpad() for the original Mini
# launchpad.LaunchpadMiniMk3() for the Mini Mk3

lp = launchpad.Launchpad() 

# Function to test the LEDs on the main 8x8 grid
def main_grid():
    lp.Reset()
    print("\n\nStarting LED Color test (Values 0 - 100)...")
    print("For each value, type what you see and press Enter.")
    print ('To stop the LED Color test just write "STOP" and it will automaticly save the progress and stop the testing.')
    lights = open("LightsMain.txt", "w")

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

        print('\nLED test complete, saving results in "LightsMain.txt"')
    
    print("Reseting LEDs")
    lp.Reset()

# Function to test the LEDs on the side 8x1/1x8 grid
def side_grid():
    lp.Reset()
    print("\n\nStarting LED Color test (Values 0 - 100)...")
    print("For each value, type what you see and press Enter.")
    print ('To stop the LED Color test just write "STOP" and it will automaticly save the progress and stop the testing.')
    lights = open("LightsSide.txt", "w")
 
    with lights:
        for l in range (101):
            mainGridLeds = [0] * 64 # Turns off all 64 main grid leds
            sideGridLeds = [l] * 16 # Turns on the side grid leds

            allLeds = mainGridLeds + sideGridLeds  #Side lights turn on with the values from 65 to 80 (So the main grid doesnt turn on too)
            lp.LedCtrlRawRapid(allLeds)

            print(f"Currently testing value: {l} ")
            seen = input("What do you see? ")
            if (seen == "STOP"):
                lp.Reset()
                break
            else: 
                lights.write(f"Value {l}:  {seen} \n")
                lp.Reset()

        print('\nLED test complete, saving results in "LightsSide.txt"')
    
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
    #lp.Reset()

    if not is_connected:
        return

    lp.LedCtrlXY(3, 4, 1, 1) # Set led at position (3,4) to amber color with low brightness
    input("\tPress Enter to change all leds to red...")
    lp.Reset()


    allLeds = [3] * 80 # Set all LEDs to a specific color - I still need to figure out the color codes but i do know that the *80 means it turns on all 80 lights
    lp.LedCtrlRawRapid(allLeds)
    input("\tPress Enter to reset...")
    lp.Reset()

    maxLedsRightSide = 8
    total = 100.00
    progress =  20.00
    percentage = int ((progress/total)*100)
    ledsToLight = int ((progress / total) * maxLedsRightSide)

    otherLeds = [0] * 64
    rightSideLeds = [44] * ledsToLight   
    remainingLeds = [0] * (maxLedsRightSide - ledsToLight)     #44 = color ; 1 = amount of lights (flipped) ; percentage = amounts of lights on between 0 and 8 lights depending on the % of completion
    allLeds = otherLeds + rightSideLeds + remainingLeds               
    lp.LedCtrlRawRapid(allLeds)
    input("\tPress Enter to reset...")
    lp.Reset()

    #maxLedsTopSide = 8
    #otherLeds = [0] * 64
    #topSideLeds = [3] * 8
    #total = 20.00
    #progress =  10.00
    ##percentage = int ((progress/total)*100)
    #ledsToLight = int ((progress / total) * maxLedsRightSide)
    #remainingLeds = [0] * (maxLedsTopSide - ledsToLight)
    #allLeds = topSideLeds + otherLeds + remainingLeds 
    #lp.LedCtrlRawRapid(allLeds)
    #input("\tPress Enter to reset...")
    #lp.Reset()  

    maxHP = 20
    actualhp = 20
    progress = (maxHP/actualhp)
    print("Top SinglePlayer")
    if (progress >= maxHP):
        lp.LedCtrlXY(0, 0, 3, 0)
        lp.LedCtrlXY(1, 0, 3, 0)
        lp.LedCtrlXY(2, 0, 3, 0)
        lp.LedCtrlXY(3, 0, 3, 0)
        lp.LedCtrlXY(4, 0, 3, 0)
        lp.LedCtrlXY(5, 0, 3, 0)
        lp.LedCtrlXY(6, 0, 3, 0)
        lp.LedCtrlXY(7, 0, 3, 0)
    elif (progress <= (maxHP/2)):
        lp.LedCtrlXY(0, 0, 3, 0)
        lp.LedCtrlXY(1, 0, 3, 0)
        lp.LedCtrlXY(2, 0, 3, 0)
        lp.LedCtrlXY(3, 0, 3, 0)
    else:
        lp.Reset()
        print("Died.")

    input("\tPress Enter to reset...")
    lp.Reset()


    #main_grid()
    
    #side_grid()

    # Reset/clear all lights on the Launchpad
    lp.Reset()
    lp.Close()

if __name__ == '__main__':
    main()