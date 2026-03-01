import novation_launchpad as launchpad
import time

# -----------------------------
# |   [0,0] ... [7,0]         |
# | -------------------       |
# | | [0,1] ... [7,1] | [8,1] |
# | |  ...       ...  |  ...  |
# | | [0,8] ... [7,8] | [8,8] |
# | -------------------       |
# -----------------------------

def main():
    lp = launchpad.LaunchKeyMini()

    if lp.Open( 0, "mini" ):
        print( " - Launchpad Mini: OK" )
    else:
        print( " - Launchpad Mini: ERROR" )
        return

    lp.ButtonFlush()

    lp.LedCtrlXY( 0, 1, [63, 0, 0])   # Red
    lp.LedCtrlXY( 7, 1, [0, 63, 0])   # Green
    lp.LedCtrlXY( 0, 8, [0, 0, 63])   # Blue
    lp.LedCtrlXY( 7, 8, [63, 63, 63]) # White

    print("Entering main loop. Press Control-C to exit.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print('')
    finally:
        print("Exit.")
        lp.Reset()
        lp.Close()

if __name__ == '__main__':
	main()