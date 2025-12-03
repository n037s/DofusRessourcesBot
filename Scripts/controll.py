# --------------- IMPORTS ------------------
import pip 
import ctypes 
import sys 
import os
import time
import random

#Import/Install win32api, win32con for clicking and keyboard 
try :
	from pynput.mouse import Controller, Button, Listener
	from pynput.keyboard import Key as Key, Listener as keylistener, Controller as keycontroller
except :
	print("module pyinput not found, importing ....")
	pip.main(['install', 'pynput'])
	from pynput.mouse import Controller, Button, Listener
	from pynput.keyboard import Key as Key, Listener as keylistener, Controller as keycontroller
	
#------------- VARIABLES -------------


# ----------------- FUNCTIONS ----------------

class MouseController :
    def __init__(self) :

        self.mouse = Controller()
        self.keyboard = keycontroller()
        self.screenSize = [1440, 900]
        self.State = 0
        self.storedPoints = []

        self.listener = Listener(
            on_click=self.on_click,)
        self.listener.start()

        self.keyListener = keylistener(
                on_press=self.on_press)
        self.keyListener.start()

    def __del__(self) :
        self.State = 0
        self.listener.stop()
        self.keyListener.stop()
        self.listener = None
        self.keyListener = None

    def setManager(self, manager) :
            self.m = manager

    def setGUI(self, GUI) :
            self.GUI = GUI
		
    def ClickOn(self, coordinates) :
        delta = (round((4 * ( random.random() - 0.5 ))), round((4 * ( random.random() - 0.5 ))))
        self.mouse.position = (coordinates[0] + delta[0], coordinates[1] + delta[1])
        time.sleep(0.1)
        self.mouse.press(Button.left)
        time.sleep(0.1)
        self.mouse.release(Button.left)

    def MoveTo(self, coordinates) :
        self.mouse.position = coordinates
        time.sleep(0.04)

    def PressKey(self, key) :
        self.keyboard.press(key)
        time.sleep(0.1)
        self.keyboard.release(key)

    def PressEchap(self) :
        self.PressKey(Key.esc)
        
    def PressF1(self) :
        self.PressKey(Key.f1)   

    def on_click(self, x, y, button, pressed):
            if (self.State == 1 and button == Button.left and pressed):
                    self.storedPoints.append((x,y))
                        
    
    def on_press(self, key):
            if key == Key.shift :
                    self.State = (self.State + 1) % 3
                    if self.State == 0 :
                            self.GUI.UpdateText("State : Stopped")
                    elif self.State == 1 :
                            self.GUI.UpdateText("State : Acquiring positions")
                            self.storedPoints = []
                    else :
                            self.GUI.UpdateText("State : Botting...")
            elif key == Key.shift_r :
                    self.m.ShutDown()
        

                    
    def Get_Points(self) :
                if self.State != 2 :
                        return None
                else :
                        return self.storedPoints
                