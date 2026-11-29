from math import sqrt
#import tkinter as tk
from PIL import Image, ImageTk
from tkinter import CENTER
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "image")
DEFAULT_IMAGE = "Frame_icon"

# Image.ANTIALIAS se eliminó en Pillow 10: con Pillow actual la app no arrancaba.
_RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS

_image_cache = {}
_image_files = None


def _image_path(name):
    """Ruta del PNG de una planta, sin distinguir mayúsculas (p. ej. 'Mexican Marigold'
    frente a 'Mexican marigold.png', que fallaba en Linux/macOS)."""
    global _image_files
    if _image_files is None:
        _image_files = {f[:-4].lower(): f for f in os.listdir(IMAGE_DIR) if f.lower().endswith(".png")}
    fname = _image_files.get(name.lower()) or _image_files[DEFAULT_IMAGE.lower()]
    return os.path.join(IMAGE_DIR, fname)

#https://tkinter-docs.readthedocs.io/en/latest/widgets/canvas.html

def moveImage(name, xAmount, yAmount, mycanvas):
    xmin = 50
    xmax = mycanvas.winfo_width() - 100
    ymin = 50
    ymax = 410 #mycanvas.winfo_width()/3
    tagname = name.replace(' ', '_')
    x = 0
    y = 0
    if len(mycanvas.find_withtag(tagname))!=0:
        objectCoords = mycanvas.coords(tagname)
        x0 = int(objectCoords[0])
        y0 = int(objectCoords[1])

        xcand = x0 + xAmount
        ycand = y0 + yAmount
        if xcand > xmin and xcand < xmax:
            x = xAmount
        else:
            x = 0
        if ycand > ymin and ycand < ymax:
            y = yAmount
        else:
            y = 0
        mycanvas.move(tagname, x, y)
    return x,y

def pinImage(l, name, x, y, side, mycanvas, role="node"):
    tagname = name.replace(' ', '_')
    imgtk2 = getImage(name, int(side / 2))
    #print("pinImage",x,y,tagname,name)
    if role=="link":
        tagname = tagname + "_link"
    imgX = mycanvas.create_image(int(x), int(y), anchor=CENTER, image=imgtk2, tag=(tagname,"icon"))

    # print(canvas.coords(name))
    name2display = l.get(name)
    chunks = getSplittedList(name2display, 15)
    #chunks = name2display.split(' ') #************
    yline = y
    fontsize = int(side /10)
    myFont = 'Helvetica ' + str(fontsize)
    for line in chunks:
        mycanvas.create_text(x, yline + fontsize *4, text=line, fill="black", font=(myFont), tags=tagname)
        yline = yline + fontsize * 2
    #print("mycanvas", tagname, mycanvas.find_withtag(tagname))

    return imgX

def getImage(name, size=50):
    """Devuelve un PhotoImage redimensionado, cacheado por (nombre, tamaño).

    Antes cada redibujado abría y redimensionaba el PNG desde disco y creaba un
    Label oculto para mantener viva la referencia (un widget nuevo por icono y
    por refresco que nunca se destruía). La caché resuelve ambas cosas.
    """
    key = (name, size)
    image = _image_cache.get(key)
    if image is None:
        photo = Image.open(_image_path(name))
        image = ImageTk.PhotoImage(photo.resize((size, size), _RESAMPLE))
        _image_cache[key] = image
    return image

def getImageLabel(mycanvas, imageId):
    tags = mycanvas.gettags(imageId)
    #print("id:", imageId)
    #print("tags:", tags)
    val = ''
    if len(tags) > 1:
        val = tags[0].replace("_"," ")
    #print("Image Label:",val)
    return val

def square(x, y,color,squareside,canvas):
    width = int(squareside / 2) - 1
    height = squareside / 2 - 1
    yoffset = int (squareside / 5)
    canvas.create_rectangle(x - width, y-height + yoffset, x + width, y + height + yoffset, fill=color)

def rect(x, y,squareside,widthside, canvas):
    yoffset = int(squareside / 5)
    canvas.create_rectangle(x, y+yoffset, x+widthside, y+yoffset + squareside)

def getCoordsOfIcon(canvas,name):
    # print("getCoordsOfIcon:",name)
    name = name.replace(" ", "_")
    objectCoords = canvas.coords(name)
    # print("objectCoords:", objectCoords)
    if len(objectCoords) > 0:
        x = objectCoords[0]
        y = objectCoords[1]
    else:
        #print("getCoordsOfIcon:",name)
        x = 0
        y = 0
    return int(x), int(y)

def getDistance(x0,y0,x1,y1):
    distance = sqrt((x1 - x0)**2 + (y1 - y0)**2)
    return distance

def getDeltaMove(x, y, x1, y1, strenght, speed):
    d = getDistance(x, y, x1, y1)
    if d > 0:
        xAmount = (x1 - x) * strenght * speed / d
        yAmount = (y1 - y) * strenght * speed / d
    else:
        xAmount = 0
        yAmount = 0
    return int(xAmount), int(yAmount)

def limitCoordinates(x,y,mycanvas): #bloquea las coordenadas si llegan al límite del marco
    xmin = 50
    xmax = mycanvas.winfo_width() - 100
    ymin = 50
    ymax = 410
    if x < xmin: x = xmin
    if y < ymin: y = ymin
    if x > xmax: x = xmax
    if y > ymax: y = ymax
    return x,y

def getSplittedList(txt,maxwidth):
    list = []
    lastwhite = 0
    start = 0
    while start < len(txt):
        limit = min(len(txt),int(start+maxwidth))
        for i in range(start,limit):
            if txt[i]==" ":
                lastwhite = i
        if lastwhite == start or i == len(txt)-1:
            lastwhite = limit
        if txt[start]==" ":
            start = start+1
        part = txt[start:lastwhite]
        list.append(part)
        start = lastwhite
    return list
