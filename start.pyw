# --------------- IMPORTS ------------------
import pip
from Scripts import imageprocessing
from Scripts import controll
from Scripts import GUI
from Scripts import fight
import time
import threading
import random
	
#------------- VARIABLES -------------


# ----------------- FUNCTIONS ----------------

class Manager() :
    def __init__(self, controller) :
        self.c = controller
        self.stop = False
        self.State = 0
        self.dt = 0.1
        self.last_ennemi_pos = [20,20]
        self.retries = 0
        self.ReadSpells()

    def __del__(self) :
        self.stop = True
        self.mainthread.join()

    def ReadSpells(self) :
        file = open("Sources/Spells.txt")
        self.spell_shortcuts = file.read()
        print(self.spell_shortcuts)

    def ShutDown(self) :
        self.c.__del__()
        self.__del__()
        self.gui.Kill()

    def setGUI(self, gui) :
        self.gui = gui

    def RunThread(self) :
        self.mainthread = threading.Thread(target=self.GetResources)
        self.mainthread.start()

    def GetResources(self) :
        while True and not self.stop :
            if self.c.State != 2 :
                time.sleep(self.dt)
                continue
            if self.State == 0: 
                pts = self.c.Get_Points()
                if pts != None :
                    for pt in pts :
                        if not self.RunLoop():
                            break
                        
                        (pos,res) = self.WaitForOneTemplate(pt)
                        if (res == 2) :
                            self.c.ClickOn(pt)
                            time.sleep(3)
                        elif (res == 3) :
                            self.State = 1 # We switch to fight mode !!
                            self.gui.UpdateText("State : Fighting")
                            self.c.ClickOn(pos)
                            time.sleep(0.2)
                            self.c.MoveTo([20,20])
                time.sleep(self.dt)
            elif self.State == 1 :
                fdt_pos = []
                while True and not self.stop and self.c.State == 2 :
                    (fdt_pos, i) = imageprocessing.WaitForOneOfWindow(["fdt", "endOfCombat", "popup"])
                    if i == 0 :
                        break
                    elif i == 1 :
                        self.State = 0
                        self.c.PressEchap()
                        self.gui.UpdateText("State : Botting...")
                        break
                    elif i == 2 :
                        self.c.PressEchap()
                        continue
                    time.sleep(0.2)
                if self.State == 0 :
                    continue
                
                self.DisableRedSquare()
                image = imageprocessing.TakeScreenshot()
                fight_datas = fight.Extract_Fight_Infos(image)
                if fight_datas == None :
                    time.sleep(0.2)
                    self.c.MoveTo([20,20])
                    self.retries += 1
                    if self.retries >= 3 :
                        self.c.PressF1()
                        self.retries = 0
                    continue
                self.retries = 0
                self.last_ennemi_pos = fight_datas.ennemi_pos

                if fight_datas.closer_movement != None :
                    self.c.ClickOn(fight_datas.closer_movement)
                    time.sleep(2)
                for spell in self.spell_shortcuts :
                    self.c.PressKey(spell)
                    time.sleep(0.6)
                    self.c.ClickOn(fight_datas.ennemi_pos)
                    time.sleep(2.5)
                    self.c.MoveTo([20,20])
                    time.sleep(0.7)

                self.c.PressF1()
                self.c.MoveTo([20,20])
                time.sleep(2)

            time.sleep(self.dt)

    def DisableRedSquare(self) :
        dx = 200
        dn = 5
        self.c.MoveTo(self.last_ennemi_pos)
        for i in range(dn): 
            pos = [self.last_ennemi_pos[0] + dx * (random.random()-0.5), self.last_ennemi_pos[1] + dx * (random.random()-0.5)]
            self.c.MoveTo(pos)
            

    def RunLoop(self) :
        return (self.c.State == 2)

    def WaitForOneTemplate(self, pt) :
        detected = False
        it, max_it = 0,15

        self.c.MoveTo(pt)
        time.sleep(0.15)

        while not detected and self.RunLoop() :
            (pos, res) = imageprocessing.WaitForOneOfWindow(["popup", "epuise", "collect", "pret"])
            if res == 0 :
                self.c.ClickOn(pos)
                time.sleep(0.5)
                self.c.MoveTo(pt)
                time.sleep(0.15)
                continue

            if (res != None) :
                return (pos,res)
            dt = random.random()/20.0
            time.sleep(dt)
            it += 1
            if (it > max_it) :
                return ([0,0], 0)
        return ([0,0], 0)


# ----------------- MAIN ----------------------
import cv2
import numpy as np
if __name__ == "__main__" :
    c = controll.MouseController()
    m = Manager(c)
    c.setManager(m)
    m.RunThread()
    maingui = GUI.gui()
    c.setGUI(maingui)
    m.setGUI(maingui)
    maingui.start()
    



    
