import socket, sys, os, pygame, math, random
from threading import Thread

#set constants & other global variables

WHITE = (255, 255, 255)
BLACK = (  0,   0,   0)
RED   = (255,   0,   0)
GREEN = (  0, 255,   0)
BLUE  = (  0,   0, 255)

speed = 3.0

#get stuff for server
serverip = "192.168.0.200"
port = 5050
try:
    os.system('cls')
except OSError:
    os.system('clear')
NAME = 'TestClient'

while True:
    if serverip == None:
        serverip = input("Please enter an IP adress: ")
        port = int(input("Please enter the server's PORT: "))

    try:
        server = socket.socket()
        server.connect((serverip, port))
        break
    except ConnectionRefusedError:
        print("Error - Invalid IP or PORT")

server.send(NAME.encode())

OtherPlayerNames = []
OtherPlayerData = []

#initialize pygame
pygame.init()
w = 800
h = 800
surface = pygame.display.set_mode((w,h))
pygame.display.set_caption("TagTestClient")

clock = pygame.time.Clock()
pygame.time.set_timer(pygame.USEREVENT, 1000) #calculates 1 second

#player varialbes
playerRect = pygame.Rect(50, 50, 10, 10)
playerColor = [GREEN]
speed = [5] #5 if runner, 7 if tagger
dashCoolDown = [0] #5 second cooldown
powerUpRects = [[]]
currentMap = [1]
gameInPlay = [True]
coolDowns = [[]]
globalServerMessage = ['']
updateMap = [False]

#load assets
invincibilityImage = pygame.image.load('assests/invincibility.png')
invisibilityImage = pygame.image.load('assests/invisibility.png')
MoveThroughWallsImage = pygame.image.load('assests/MoveThroughWalls.png')
SlowDownImage = pygame.image.load('assests/SlowDown.png')
SpeedBoostImage = pygame.image.load('assests/SpeedBoost.png')

def debug():
    '''
    takes in server message
    prints a bunch of random stuff
    '''

    print(globalServerMessage)
    print(powerUpRects)


def showMessage(words, x, y, font_type, size, color, bg=None):
    '''
    renders text onto the screen
    ima just copy this from hcp
    use this to anounce what's going on ex. who joined, special event, who left
    '''
    font = pygame.font.SysFont(font_type, size, True, False)
    text = font.render(words, True, color, bg)
    textBounds = text.get_rect()
    textBounds.center = (x, y)
    surface.blit(text, textBounds)

def drawPowerUps():
    '''
    doesn't take in anything
    loops through the powerupRects
    blits them on the screen
    doesn't return anything
    '''
    try:
        for i in range(0, len(powerUpRects[0]), 2):
            image = None
            if powerUpRects[0][i] == 'speed':
                image = SpeedBoostImage
            if powerUpRects[0][i] == 'invincablitly':
                image = invincibilityImage
            if powerUpRects[0][i] == 'invisibility':
                image = invisibilityImage
            if powerUpRects[0][i] == 'move through walls':
                image = MoveThroughWallsImage
            if powerUpRects[0][i] == 'slow tagger':
                image = SlowDownImage
        
            surface.blit(image, powerUpRects[0][i + 1])
        
    except ValueError:
        print('Value')

def drawOtherPlayers():
    '''
    doesn't take in any paramaters
    gets the player color
    draws each other player on the screen
    doesn't return anything
    '''
    
    for other in OtherPlayerData:
        try:
            color = getPlayerColor(other['color'])
            pygame.draw.rect(surface, color, [int(other['x']), int(other['y']), 10, 10])
        except TypeError:
            print(other)

def loadMap(fileName):
    mapRects = []
    with open(fileName) as filey:
        filed = filey.readlines()
        for row in range(len(filed)):
            lineSplit = filed[row].strip().split(',')
            for colum in range(len(lineSplit)):
                if int(lineSplit[colum]) == 1:
                    mapRects.append(pygame.Rect(20 * colum, 20 * row, 20, 20))

    return mapRects

    

def updateOtherplayers(serverMessage):
    '''
    takes in server message
    updates where all the other player rects are and their color
    doesnt' return anything
    '''
    #print(serverMessage)
    if serverMessage[0] not in OtherPlayerNames:
        OtherPlayerNames.append(serverMessage[0])
        OtherPlayerData.append({'name':serverMessage[0], 'x':int(serverMessage[1]), 'y':int(serverMessage[2]), 'color':serverMessage[3]})
    else:
        for i in range(len(OtherPlayerData)):
            if OtherPlayerData[i]['name'] == serverMessage[0]:
                OtherPlayerData[i]['x'] = int(serverMessage[1])
                OtherPlayerData[i]['y'] = int(serverMessage[2])
                OtherPlayerData[i]['color'] = serverMessage[3]


def updatePlayer(serverMessage):
    '''
    takes in server message
    update this client player's speed, color, PowerUps that are in the game, and what map it is
    '''
    speed[0] = int(serverMessage[1])
    playerColor[0] = serverMessage[2]

    rectThingy = []
    listSplit = serverMessage[3].split(',')
    for i in range(1, len(listSplit), 2):
        rectThingy.append(listSplit[i-1])
        slashSplit = listSplit[i].split('/')
        rectThingy.append(pygame.Rect(int(slashSplit[0]), int(slashSplit[1]), int(slashSplit[2]), int(slashSplit[3])))
    #print(rectThingy)
    powerUpRects[0] = rectThingy
    if currentMap[0] != int(serverMessage[4]):
        currentMap[0] = serverMessage[4]
        updateMap[0] = True

    coolDowns[0] = serverMessage[5].split(',')



def listenToServer():
    '''
    Will get server message - format: unknown
    '''
   
    serverM = server.recv(1024).decode()
    seperatedMessage = serverM.split("$")

    for message in seperatedMessage:
        serverMessage = message.split(":")
        globalServerMessage[0] = serverMessage
        #os.system('cls')
        if serverMessage[0] == "!REMOVE":
            OtherPlayerNames.remove(serverMessage[1])
            for clientThingy in OtherPlayerData:
                if clientThingy['name'] == serverMessage[1]:
                    OtherPlayerData.remove(clientThingy)
        elif serverMessage[0] == '':
            pass
        elif serverMessage[0] != NAME:
            updateOtherplayers(serverMessage)
        else:
            updatePlayer(serverMessage)
        
        if gameInPlay[0] == False:
            break

        #print(serverMessage)

def checkCollitions(mapRects):
    if playerRect.collidelistall(mapRects):
        return True
    return False

        

def movePlayer(keys, mapRects):
    '''
    changes the player rect x and y based on what keys are pressed
    use xmove and ymove to change the position so we can multiply it by speed and if we dash
    '''
    xMove = 0
    yMove = 0
    fxMove = 0
    fyMove = 0
    dash = 0 

    if keys[pygame.K_LSHIFT] and dashCoolDown[0] == 0:
        dash = 20
        dashCoolDown[0] = 5

    if keys[pygame.K_w] or keys[pygame.K_UP]: 
        yMove -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        yMove += 1
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        xMove -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        xMove += 1

    

    fxMove = xMove * (speed[0] + dash)
    fyMove = yMove * (speed[0] + dash)

    try:
        playerRect.x += fxMove
        if  coolDowns[0][4] == '0':
            while checkCollitions(mapRects):
                if fxMove != 0:
                    playerRect.x -= xMove
                else:
                    playerRect.x -= 1
        playerRect.y += fyMove
        if  coolDowns[0][4] == '0':
            while checkCollitions(mapRects):
                if fyMove != 0:
                    playerRect.y -= yMove
                else:
                    playerRect.y -= 1
    except IndexError:
        pass
    
    while playerRect.bottom > h - 20:
        playerRect.bottom -= 1
    while playerRect.top < 20:
        playerRect.top += 1
    while playerRect.left < 20:
        playerRect.left += 1
    while playerRect.right > w - 20:
        playerRect.right -= 1


def getPlayerColor(tupedColor):
    '''
    because tuples are broken here we have to fix them
    takes in the tuple
    returns the color
    '''
    if tupedColor == "[(0, 255, 0)]":
        return GREEN
    if tupedColor == "['(0, 255, 0)']":
        return GREEN
    if tupedColor == "(0, 255, 0)":
        return GREEN
    if tupedColor == "[(255, 0, 0)]":
        return RED
    if tupedColor == "['(255, 0, 0)']":
        return RED
    if tupedColor == "(255, 0, 0)":
        return RED
    if tupedColor == "[(255, 255, 255)]":
        return WHITE
    if tupedColor == "['(255, 255, 255)']":
        return WHITE
    if tupedColor == "(255, 255, 255)":
        return WHITE

def drawScreen(mapRects):
    '''
    draws which map
    player
    other players
    Renders if dash is available
    '''
    for rect in mapRects:
        pygame.draw.rect(surface, BLACK, rect)
    if len(powerUpRects[0]) > 0:
        drawPowerUps()
    drawOtherPlayers()
    color = getPlayerColor(str(playerColor[0]))
    if color == WHITE:
        pygame.draw.rect(surface, GREEN, playerRect, 2)
    else:
        pygame.draw.rect(surface, color, playerRect)

    if dashCoolDown[0] == 0:
        showMessage("Dash", w/10, h * 9/10, 'Consolas', 20, GREEN)
    else:
        showMessage(str(dashCoolDown[0]), w/10, h * 9/10, 'Consolas', 20, RED)

def main():
    mapRects = loadMap(f"map/map{currentMap[0]}.txt")
    while True:
        pInfo = f"{NAME}:{playerRect.x}:{playerRect.y}:{playerColor}:" #im pretty sure we can use the extr colon to fix up the problem when mutliple clients from different computer send something on the same tick
        Thread(target = listenToServer).start()
        for event in pygame.event.get():
            if (event.type == pygame.QUIT) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                server.send("!DISCONNECT".encode())
                gameInPlay[0] = False
                pygame.quit()
                sys.exit()

            if event.type == pygame.USEREVENT and dashCoolDown[0] != 0: #counts down the dash cooldown
                dashCoolDown[0] -= 1
            
            #single press keys go here

        #holding keys go here
        keys = pygame.key.get_pressed()

        #game logic
        movePlayer(keys, mapRects)

        if updateMap[0]:
            mapRects = loadMap(f"map/map{currentMap[0]}.txt")
            updateMap[0] = False
        

        #rendering code
        surface.fill(WHITE)
        #place that here
        drawScreen(mapRects)

        
        #print(OtherPlayerNames, OtherPlayerData)
        #debug()
        server.send(pInfo.encode())
        pygame.display.update()
        clock.tick(60)
main()