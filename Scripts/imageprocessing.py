# --------------- IMPORTS ------------------
import pip 
import time

#Import/Install numpy for computations 
try :
	import numpy as np
except :
	print("module numpy not found, importing ....")
	pip.main(['install', 'numpy'])
	import numpy as np

#Import/Install pyautogui for screenshot 
try :
	import pyautogui
except :
	print("module pyautogui not found, importing ....")
	pip.main(['install', 'pyautogui'])
	import pyautogui

#Import/Install cv2 for screenshot 
try :
	import cv2
except :
	print("module cv2 not found, importing ....")
	pip.main(['install', 'opencv-python'])
	import cv2

	
#------------- VARIABLES -------------

Pictures_Dict = {
        "epuise" : "epuise.png",
        "collect" : "collecter.png",
        "pret" : "pret.png", 
        "fdt" : "findetour.png",
        "endOfCombat" : "CombatTermine.png",
        "popup" : "QuitCross.png"
}

global last_size
# ----------------- FUNCTIONS ----------------

def GetLastTemplateSize() :
	global last_size
	return last_size

def TakeScreenshot() :
    screen = pyautogui.screenshot()
    return cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)

def DetectInto(image, template) :
    res = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
    loc = np.where(res >= 0.75)
    for pt in zip(*loc[::-1]):
        return pt
    return [0,0]

def ComputeCenter(point, template) :
    return [int(point[0] + len(template[0])/2) , int(point[1]+len(template)/2)]

def WaitForOneOfWindow(qualifs) :
    im = TakeScreenshot()
    for i in range(len(qualifs)) :
        qualif = qualifs[i]
        template = cv2.imread("Sources/"+Pictures_Dict[qualif])

        e = DetectInto(im, template)
        if (e != [0, 0]) :
            cv2.rectangle(im, (e[0], e[1]), (e[0]+len(template[0]), e[1]+len(template)), (0,0,255), 2)
            cv2.imwrite("Detected_result.png", im)
            return (ComputeCenter(e, template), i)
    return (None, None)
    

def WaitForAWindow(qualif) :
    detected = False
    it, max_it = 0, 4
    template = cv2.imread("Sources/"+Pictures_Dict[qualif])

    while not detected :
        im = TakeScreenshot()
        e = DetectInto(im, template)
        
        if (e != [0, 0]) :
            print("detected")
            cv2.rectangle(im, (e[0], e[1]), (e[0]+len(template[0]), e[1]+len(template)), (0,0,255), 2)
            cv2.imwrite("Detected_result.png", im)
            global last_size
            last_size = [len(template[0]), len(template)]
            return ComputeCenter(e,template)
            
        time.sleep(0.02)
        it += 1
        if (it > max_it) :
            return [0,0]

def IsAPicIn(qualif) :
        detected = False
        template = cv2.imread("Sources/"+Pictures_Dict[qualif])

        im = TakeScreenshot()
        e = DetectInto(im, template)
        if (e != [0, 0]) :
            print("detected")
            return True
        else :
            return False
                
        
