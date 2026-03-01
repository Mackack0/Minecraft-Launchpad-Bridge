import novation_launchpad as launchpad

def main():
    # Initialize the Launchpad
    lp = launchpad.Launchpad()
    if not lp.Open():
        print("Could not open Launchpad.")
        return

    try:
        # Sets the color of the button at (0, 0) to red
        lp.LedCtrlXY(0, 1, 3)

        # Waits for a button press
        print("Press any button on the Launchpad...")
        while True:
            event = lp.ButtonStateXY()
            if event:
                x, y, pressed = event
                if pressed:
                    print(f"Button at ({x}, {y}) pressed.")
                    break
    finally:
        # Clears the Launchpad and close the connection
        lp.Reset()
        lp.Close()
    


if __name__ == "__main__":   
    main()



