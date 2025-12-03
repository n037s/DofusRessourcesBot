# --------------- IMPORTS ------------------
import pip 
import time
import math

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

# Thresholds in HSV space 
lower_blue = np.array([80, 130, 0])
upper_blue = np.array([160, 255, 255])

lower_red = np.array([0, 240, 100])
upper_red = np.array([10, 255, 255])

lower_green = np.array([40, 150, 100])
upper_green = np.array([50, 255, 255])

lower_white = np.array([0,0,168])
upper_white = np.array([172,111,255])

crop_percent = 0.2

# ----------------- FUNCTIONS ----------------

class FightInfos :
    def __init__(self, ennemi, allies, movements, closer) :
        self.ennemi_pos = ennemi
        self.allies_pos = allies
        self.movements_pos = movements
        self.closer_movement = closer


def extract_squares(image) :
        # Load image, grayscale, median blur, sharpen image
        #cv2.imwrite("init.png", image)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        sharpen_kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpen = cv2.filter2D(gray, -1, sharpen_kernel)

        # Threshold and morph close
        thresh = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)[1]
        #cv2.imwrite("thresh.png", thresh)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
        close = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
        #cv2.imwrite("closed.png", close)
        kernel_ones = np.ones((5, 5), np.uint8) 
        dilated = cv2.dilate(close, kernel, iterations=1) 
        #cv2.imwrite("dilated.png", dilated)

        # Find contours and filter using threshold area
        cnts = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = cnts[0] if len(cnts) == 2 else cnts[1]

        return Filter_Contours(cnts, image)

def extract_movements(image) :
        # Load image, grayscale, median blur, sharpen image
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.medianBlur(gray, 5)
        sharpen_kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpen = cv2.filter2D(blur, -1, sharpen_kernel)

        # Threshold and morph close
        thresh = cv2.threshold(sharpen, 160, 255, cv2.THRESH_BINARY)[1]
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
        close = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)

        # Find contours and filter using threshold area
        cnts = cv2.findContours(close, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        cnts = cnts[0] if len(cnts) == 2 else cnts[1]
        return cnts

def Extract_Points_sized(cnts, ds) :
        min_area = 40
        max_area = 500
        pts = []
        for c in cnts:
            area = cv2.contourArea(c)
            M = cv2.moments(c)
            if area > min_area and area < max_area and M['m00'] != 0:
                cx = int(M['m10']/M['m00'])
                cy = int(M['m01']/M['m00'])
                pts.append((cx + ds[0], cy + ds[1]))
        return pts

def extrat_Points(ctn, ds) :
        pts = []
        for i in ctn:
                M = cv2.moments(i)
                if M['m00'] != 0:
                        cx = int(M['m10']/M['m00'])
                        cy = int(M['m01']/M['m00'])
                        pts.append((cx + ds[0], cy + ds[1]))
        return pts

def HighLightPoints(image, pts, color, text) :
        for pt in pts :
                Draw_Point(image, pt, color, text)


def Draw_Point(im, pos, color, text) :
        cv2.circle(im, [int(pos[0]), int(pos[1])], 7, color, -1)
        cv2.putText(im, str(text), (int(pos[0]) - 20, int(pos[1]) - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3)

def Min_Distance(ref, pts, factor = 1.0) :
        min_dist = 10000
        min_i = 0
        
        for i in range(len(pts)) :
                pt = pts[i]
                dist = math.sqrt(math.pow(pt[0]-ref[0],2)+factor*math.pow(pt[1]-ref[1],2))
                if dist < min_dist :
                        min_dist = dist
                        min_i = i
        return pts[min_i]

def DetectLines(im, delta) :
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 150, 50, apertureSize=3)

    rho = 1  # distance resolution in pixels of the Hough grid
    theta = np.pi / 180  # angular resolution in radians of the Hough grid
    threshold = 10  # minimum number of votes (intersections in Hough grid cell)
    min_line_length = 20  # minimum number of pixels making up a line
    max_line_gap = 5  # maximum gap in pixels between connectable line segments
    line_image = np.copy(im)  # creating a blank to draw lines on

    # Run Hough on edge detected image
    # Output "lines" is an array containing endpoints of detected line segments
    lines = cv2.HoughLinesP(edges, rho, theta, threshold, np.array([]), min_line_length, max_line_gap)
    h_lines, v_lines = [],[]
    for line in lines:
        for x1,y1,x2,y2 in line:
            if (abs(x2 - x1) < 2) :
                v_lines.append(line)
                cv2.line(line_image,(x1,y1),(x2,y2),(255,0,0),3)
            if (abs(y2-y1) < 4) :
                h_lines.append(line)
                cv2.line(line_image,(x1,y1),(x2,y2),(0,255,0),3)
    min_dist = 15
    result_points = []
    for h in h_lines :
        h_p1 = np.array([h[0][0], h[0][1], 0])
        h_p2 = np.array([h[0][2], h[0][3], 0])
        for v in v_lines :
            v_p1 = np.array([v[0][0], v[0][1], 0])
            v_p2 = np.array([v[0][2], v[0][3], 0])
            (p1, p2, res) = closestDistanceBetweenLines(h_p1,h_p2,v_p1,v_p2,clampAll=True)
            if res < min_dist :
                result_points.append(p1[0:2])
                result_points.append(p2[0:2])
                Draw_Point(line_image, p1, (255, 255, 0), "bim")
    
    return result_points

def Resize(im, delta = 5) :
    points = DetectLines(im, delta)

    mini_x, maxi_x = 10000, 0
    mini_y, maxi_y = 10000, 0
    for point in points:
        x, y = int(point[0]), int(point[1])
        mini_x = min(mini_x, x)
        maxi_x = max(maxi_x, x)
        mini_y = min(mini_y, y)
        maxi_y = max(maxi_y, y)
    result = im.copy() * 0
    result[mini_y:maxi_y, mini_x:maxi_x] = im[mini_y:maxi_y, mini_x:maxi_x]
    return (result, mini_y, maxi_y, mini_x, maxi_x)


def Extract_Fight_Infos(im) :
    #cv2.imwrite("input.png", im)
    # crop image to avoid perturbations
    (h, w) = im.shape[:2]

    dh = -30

    pts1 = np.float32([[0,h/2 - dh],[w/2,0],[w,h/2 + dh]])
    pts2 = np.float32([[0,0],[w/1.5,0],[w/1.5,h]])
    
    im = warpImage(im, pts1, pts2)
    (im, mini_y, maxi_y, mini_x, maxi_x) = Resize(im, 3)
    im = warpImage(im, pts2, pts1)

    ori = im[::]
    w,h = im.shape[:2]
    dw = int(w*crop_percent)
    dh = int(h*crop_percent)

    im = im[dw:w-dw, dh:h-dh]

    #cv2.imwrite("cropped.png", im)
    # It converts the BGR color space of image to HSV color space 
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV) 

    # preparing the mask to overlay 
    mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
    mask_red = cv2.inRange(hsv, lower_red, upper_red)
    mask_green = cv2.inRange(hsv, lower_green, upper_green)
      
    # The black region in the mask has the value of 0,  
    blue = cv2.bitwise_and(im, im, mask = mask_blue)
    red = cv2.bitwise_and(im, im, mask = mask_red)
    green = cv2.bitwise_and(im, im, mask = mask_green)

    #cv2.imwrite("red.png", red)

    allies = extrat_Points(extract_squares(blue), [dh, dw])
    ennemies = extrat_Points(extract_squares(red), [dh, dw])
    movements = extrat_Points(extract_movements(green), [dh, dw])

    if len(ennemies) <= 0 :
        return None

    ennemi = Min_Distance([(h - 2*dh)/2.0, (w - 2 * dw)/2.0], ennemies)
    Draw_Point(ori, ennemi, (0, 0, 0), "ennemi")
    #cv2.imwrite("ennemi_flagged.png", ori)
    
    if len(movements) > 0 :
        move_to = Min_Distance(ennemi, movements, 2.0)
    else :
        move_to = None  
    
    if len(allies) <= 0 :
        return FightInfos(ennemi, None, movements, move_to)

    return FightInfos(ennemi, allies, movements, move_to)

def Distance(pt1, pt2, factor) :
    return math.sqrt(math.pow(pt1[0]-pt2[0],2)+factor*math.pow(pt1[1]-pt2[1],2))

def RectArea(rect) :
    d1 = Distance(rect[0][0], rect[1][0], 2)
    d2 = Distance(rect[1][0], rect[2][0], 2)
    return d1*d2

def Filter_Contours(contours, im) :
    cpy = im.copy()
    cpy1 = im.copy()
    cpy2 = im.copy()
    max_dp = 1
    result = []
    for contour in contours :
        hull = cv2.convexHull(contour)
        peri = cv2.arcLength(hull, closed=True)
        rect = cv2.approxPolyDP(hull, 0.04 * peri, closed=True)
        if (len(rect) != 4) :
            continue  
        cpy1 = cv2.drawContours(cpy1, contour, -1, (255, 0, 0), 3)
        cpy2 = cv2.polylines(cpy2, [rect], True, (255, 255, 0), 2)
        #cv2.imwrite("allcontours.png", cpy1)
        #cv2.imwrite("allapproxs.png", cpy2)

        # Compute size of the rectangle
        d1 = Distance(rect[0][0], rect[1][0], 1.5)
        d2 = Distance(rect[2][0], rect[3][0], 1.5)
        d3 = Distance(rect[1][0], rect[2][0], 1.5)
        d4 = Distance(rect[3][0], rect[0][0], 1.5)
        
        dp = (abs(d1 - d2) + abs(d3 - d4)) / (d1 + d2 + d3 + d4)
        area = RectArea(rect)
        
        pts = np.array(rect,np.int32)
        pts = pts.reshape((-1, 1, 2))
        cpy = cv2.polylines(cpy, [pts], True, (255, 25, 255), 2)
        cv2.putText(cpy, str(area) + " // " + str(dp), rect[0][0], cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
        #cv2.imwrite("allrectangles.png", cpy)

        if  dp < max_dp and area > 50 and area < 4000 :    
            result.append(rect)
            max_dp = dp
            pts = np.array(rect,np.int32)
            pts = pts.reshape((-1, 1, 2))
            cpy1 = cv2.polylines(cpy1, [pts], True, (255, 25, 255), 2)
            cv2.putText(cpy1, str(area) + " // " + str(dp), rect[0][0], cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            #cv2.imwrite("rectangles keeped.png", cpy1)
    return result

def warpImage(im, pts1, pts2) :
    rows,cols,ch = im.shape
    M = cv2.getAffineTransform(pts1,pts2)
    return cv2.warpAffine(im,M,(cols,rows))

def hough_inter(theta1, rho1, theta2, rho2):
    A = np.array([[cos(theta1), sin(theta1)], 
                  [cos(theta2), sin(theta2)]])
    b = np.array([rho1, rho2])
    return np.linalg.lstsq(A, b)[0] # use lstsq to solve Ax = b, not inv() which is unstable

def line_intersection(line1, line2):
    xdiff = (line1[0][0] - line1[0][2], line2[0][0] - line2[0][2])
    ydiff = (line1[0][1] - line1[0][3], line2[0][1] - line2[0][3])

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    div = det(xdiff, ydiff)
    if div == 0:
       return (0,0)

    d = (det(*line1), det(*line2))
    x = det(d, xdiff) / div
    y = det(d, ydiff) / div
    return x, y


def closestDistanceBetweenLines(a0,a1,b0,b1,clampAll=False,clampA0=False,clampA1=False,clampB0=False,clampB1=False):

    ''' Given two lines defined by numpy.array pairs (a0,a1,b0,b1)
        Return the closest points on each segment and their distance
    '''

    # If clampAll=True, set all clamps to True
    if clampAll:
        clampA0=True
        clampA1=True
        clampB0=True
        clampB1=True


    # Calculate denomitator
    A = a1 - a0
    B = b1 - b0
    magA = np.linalg.norm(A)
    magB = np.linalg.norm(B)
    
    _A = A / magA
    _B = B / magB
    
    cross = np.cross(_A, _B);
    denom = np.linalg.norm(cross)**2
    
    
    # If lines are parallel (denom=0) test if lines overlap.
    # If they don't overlap then there is a closest point solution.
    # If they do overlap, there are infinite closest positions, but there is a closest distance
    if not denom:
        d0 = np.dot(_A,(b0-a0))
        
        # Overlap only possible with clamping
        if clampA0 or clampA1 or clampB0 or clampB1:
            d1 = np.dot(_A,(b1-a0))
            
            # Is segment B before A?
            if d0 <= 0 >= d1:
                if clampA0 and clampB1:
                    if np.absolute(d0) < np.absolute(d1):
                        return a0,b0,np.linalg.norm(a0-b0)
                    return a0,b1,np.linalg.norm(a0-b1)
                
                
            # Is segment B after A?
            elif d0 >= magA <= d1:
                if clampA1 and clampB0:
                    if np.absolute(d0) < np.absolute(d1):
                        return a1,b0,np.linalg.norm(a1-b0)
                    return a1,b1,np.linalg.norm(a1-b1)
                
                
        # Segments overlap, return distance between parallel segments
        return None,None,np.linalg.norm(((d0*_A)+a0)-b0)
        
    
    
    # Lines criss-cross: Calculate the projected closest points
    t = (b0 - a0);
    detA = np.linalg.det([t, _B, cross])
    detB = np.linalg.det([t, _A, cross])

    t0 = detA/denom;
    t1 = detB/denom;

    pA = a0 + (_A * t0) # Projected closest point on segment A
    pB = b0 + (_B * t1) # Projected closest point on segment B


    # Clamp projections
    if clampA0 or clampA1 or clampB0 or clampB1:
        if clampA0 and t0 < 0:
            pA = a0
        elif clampA1 and t0 > magA:
            pA = a1
        
        if clampB0 and t1 < 0:
            pB = b0
        elif clampB1 and t1 > magB:
            pB = b1
            
        # Clamp projection A
        if (clampA0 and t0 < 0) or (clampA1 and t0 > magA):
            dot = np.dot(_B,(pA-b0))
            if clampB0 and dot < 0:
                dot = 0
            elif clampB1 and dot > magB:
                dot = magB
            pB = b0 + (_B * dot)
    
        # Clamp projection B
        if (clampB0 and t1 < 0) or (clampB1 and t1 > magB):
            dot = np.dot(_A,(pB-a0))
            if clampA0 and dot < 0:
                dot = 0
            elif clampA1 and dot > magA:
                dot = magA
            pA = a0 + (_A * dot)

    
    return pA,pB,np.linalg.norm(pA-pB)
