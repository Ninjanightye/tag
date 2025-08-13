import socket, sys, os, pygame, math, random
from threading import Thread
pygame.init()

#colors
WHITE = (255, 255, 255)
BLACK = (  0,   0,   0)
RED   = (255,   0,   0)
GREEN = (  0, 255,   0)
BLUE  = (  0,   0, 255)

#init server
HOST = socket.gethostname()
SERVER = socket.gethostbyname(HOST)
PORT = 5050
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((str(SERVER), PORT))

Clients = []
clientNames = [] #just makes my life easy
clientData = [] #should be {'name', 'rect', 'speed', 'color', 'tagger=bool', 'taggable=bool', 'Move Through Walls'=bool, 'cooldowns=[speedboost,slowed,invisiblity,invincablitly,moveThroughWalls]'}
AvailablePowerups = [] #should be {'id', 'type', 'rect'}
POWERUPS = ['speed', 'invisibility', 'invincablitly', 'slow tagger', 'move through walls']
currentMap = [1]


#pygame Stuff
pygame.time.set_timer(pygame.USEREVENT, 1000)
clock = pygame.time.Clock()
w = 800
h = 800

def getClientData(clientName):
    '''
    takes in the clientName
    finds the name in client data
    then returns name, speed, color, powerups, map, and cooldowns
    '''
    #make powerup string   (, for lists / for tuples - for dictionaries(idk how i would use these))
    powerUpmessage = ''
    for ppdoodoo in AvailablePowerups:
        powerUpmessage += f"{ppdoodoo['type']},{str(ppdoodoo['rect'].x)}/{str(ppdoodoo['rect'].y)}/{str(ppdoodoo['rect'].width)}/{str(ppdoodoo['rect'].height)},"

    cooldownsMessage = ''
    for player in clientData:
        if player['name'] == clientName:
            for cooldown in player['cooldowns']:
                cooldownsMessage += str(cooldown) + ','

    for clientThingy in clientData:
        if clientThingy['name'] == clientName:
            return f"{clientName}:{clientThingy['speed']}:{clientThingy['color']}:{powerUpmessage}:{currentMap[0]}:{cooldownsMessage}$"

def talkToClients(senderName, message):
    '''
    packages the message
    sends it to other clients
    and also sends a different message to the person who sent the thingy
    '''
    for client in Clients:
        clientSocket = client['clientSocket']
        clientName = client['clientName']
        if senderName != clientName:
            clientSocket.send(message.encode())#sends message to other clients
        if senderName == clientName: #sends a message to the client that sent a message updating their side
             clientSocket.send(getClientData(clientName).encode())
            

def updateServerPlayers(serverMessage):
    '''
    this just updates the playerRects on the server for the mainServer function
    '''
    serverMessage = serverMessage.split(':')
    if serverMessage[0] not in clientNames: #adds new player's data to the server
         clientNames.append(serverMessage[0])
         clientData.append({'name': serverMessage[0], 'rect': pygame.Rect(int(serverMessage[1]), int(serverMessage[2]), 10, 10), 'speed' : 5, 'color' : GREEN, 'tagger' : False, 'taggable': True, 'Move Through Walls': False, 'cooldowns' : [0, 0, 0, 0, 0]})
    else: #updates player data in the server
         for clientThingy in clientData:
              if clientThingy['name'] == serverMessage[0]:
                   clientThingy['rect'] = pygame.Rect(int(serverMessage[1]), int(serverMessage[2]), 10, 10)

def loadMap(fileName):
    '''
    takes in the file name of the map
    reads the lines for 1s and puts a block there
    returns a list of each rect
    '''
    mapRects = []
    with open(fileName) as filey:
        filed = filey.readlines()
        for row in range(len(filed)):
            lineSplit = filed[row].strip().split(',')
            for colum in range(len(lineSplit)):
                if int(lineSplit[colum]) == 1:
                    mapRects.append(pygame.Rect(20 * colum, 20 * row, 20, 20))

    return mapRects

def updateCountDown():
    '''
    doesn't take in anything
    loops through each client to get their countdown
    if the counter isn't 0 lower it by 1
    changes by the second
    doesn't return anything
    '''
    for player in clientData:
        for countdown in range(len(player['cooldowns'])):
            if player['cooldowns'][countdown] > 0:
                player['cooldowns'][countdown] -= 1


def checkTaggerCollide():
    '''
    doesn't take in anything
    checks if tagger collide has collided with anyone
    if it does it sets tagger to the other person and gives the original tagger a 3 second invicibility and keeps his speed for 3 seconds
    '''
    for player in clientData:
        if player['tagger']:
            for people in clientData:
                if player['rect'].colliderect(people['rect']) and people['taggable']:
                    player['tagger'] = False
                    player['taggable'] = False
                    player['cooldowns'][3] += 3
                    player['color'] = GREEN
                    people['tagger'] = True
                    people['color'] = RED
                    people['speed'] = 7

def resetEffects():
    '''
    doesn't take input
    checks through coundown 
    removes effects if count is zero and not tagger
    '''
    for player in clientData:
        if player['cooldowns'][0] == 0 and not(player['tagger']):
            player['speed'] = 5
        if player['cooldowns'][2] == 0 and not(player['tagger']):
            player['color'] = GREEN
        if player['cooldowns'][3] == 0 and not(player['tagger']):
            player['taggable'] = True
        if player['cooldowns'][4] == 0 and not(player['tagger']):
            player['Move Through Walls'] = False
        
        if player['cooldowns'][1] == 0 and player['tagger']:
            player['speed'] = 7
        if player['cooldowns'][1] == 0 and not(player['tagger']):
            player['speed'] = 5
            
            
def playerCollitions():
    '''
    doesn't take in anything
    if player rect colldies with the powerups
    change players thingy 
    '''
    for player in clientData:
        for powerUP in AvailablePowerups:
            if player['rect'].colliderect(powerUP['rect']) and not(player['tagger']):
                if powerUP['type'] == 'speed':
                    player['speed'] = 7
                    player['cooldowns'][0] += 5
                if powerUP['type'] == 'invisibility':
                    player['color'] = (255, 255, 255)
                    player['cooldowns'][2] += 5
                if powerUP['type'] == 'invincablitly':
                    player['taggable'] = False
                    player['cooldowns'][3] += 5
                if powerUP['type'] == 'move through walls':
                    player['Move Through Walls'] = True
                    player['cooldowns'][4] += 5
                if powerUP['type'] == 'slow tagger':
                    for tagger in clientData:
                        if tagger['tagger'] == True:
                            tagger['speed'] = 3
                            tagger['cooldowns'][1] += 5
                AvailablePowerups.remove(powerUP)
    
                

def spawnPowerUps(num, mapRects):
    '''
    takes in how many power ups to spawn 
    gets the num amount of power ups
    gets random powerups
    appends the power ups to available powerups
    returns nothing
    '''
    for i in range(num):
        powerUp = random.choice(POWERUPS)
        x = random.randint(0, w)
        y = random.randint(0, h)
        run = True
        while run:
            x = random.randint(0, w)
            y = random.randint(0, h)
            if not(pygame.Rect(x, y, 20, 20).collidelistall(mapRects)):
                run = False
            for pen in AvailablePowerups:
                if pygame.Rect(x, y, 20, 20).colliderect(pen['rect']):
                    run = True


        
        AvailablePowerups.append({'id': len(AvailablePowerups), 'type': powerUp, 'rect': pygame.Rect(x, y, 20, 20)})


def getRandomMap():
    '''
    doesn't take in anything
    gets a random map
    sets the map to the map number
    '''
    currentMap[0] = random.randint(1,3)

def chooseRandomTagger():
    '''
    doesn't take in anything
    takes the len of playerdatas
    randomly chooses a person to be tagger 
    changes their bool to true 
    '''
    try:
        player = random.randint(0, len(clientData) - 1)
    except ValueError:
        player = 0
    try:
        clientData[player]['tagger'] = True
        clientData[player]['color'] = RED
        clientData[player]['speed'] = 7
    except IndexError:
        #print(clientData)
        pass

    

def mainServer():
    '''
    main function that runs on the server
    this calculates who is tagger, runner, which map, powerups, and rounds
    calculates the collitions aswell
    '''
    print("match started")
    start = True
    gameTick = 0
    matchInit = 300 #5 minute matches
    matchTime = matchInit
    mapRects = loadMap(f"map/map{currentMap[0]}.txt")
    while True:
        for event in pygame.event.get():
            if event.type == pygame.USEREVENT:
                updateCountDown()
                gameTick += 1
                if matchTime > 0:
                    matchTime -= 1
                if gameTick % 15 == 0:
                    spawnPowerUps(1, mapRects)

        if start:
            chooseRandomTagger()
            getRandomMap()
            mapRects = loadMap(f"map/map{currentMap[0]}.txt")
            spawnPowerUps(5, mapRects)
            AvailablePowerups.append({'id': 0, 'type': 'invisibility', 'rect': pygame.Rect(100, 30, 20, 20)})
            start = False


        if len(clientData) < 1:
            AvailablePowerups.clear()
            print("match ended")
            break
        
        checkTaggerCollide()
        playerCollitions()
        resetEffects()

        clock.tick(60)


def ListenToClients(client):
    '''
    gets the client message and updates clientData from it.
    then it sends it to every other client
    messages recieved should be name, playerRect
    '''
    clientName = client['clientName']
    clientSocket = client['clientSocket']
    while True:
            try:
                clientMessage = clientSocket.recv(1024).decode()
            except ConnectionResetError:
                clientMessage = "!DISCONNECT"
            #print(client_name, client_message)
            if clientMessage.strip() == "!DISCONNECT":
                print(f"{clientName} left")
                Clients.remove(client)
                clientNames.remove(client['clientName'])
                for clientThing in clientData:
                     if clientThing['name'] == clientName:
                          clientData.remove(clientThing)
                clientSocket.close()
                talkToClients(clientName, f"!REMOVE:{clientName}")
                break
            else:
                updateServerPlayers(clientMessage)
                talkToClients(clientName, clientMessage)
    

def initServer():
    '''
    Initializes the server and gets clients ip and port
    Gets their name on first thier first message
    adds it to the list of clients and starts listening for other messages from that client and others
    '''
    server.listen(10)
    print(f"Server on {SERVER} waiting for connection....")
    while True:
        clientSocket, address = server.accept()
        print("Connection from: " + str(address))
        clientName = clientSocket.recv(1024).decode()
        print( clientName + " has joined the server!")
        client = {'clientName': clientName, 'clientSocket': clientSocket}
        Clients.append(client)
        Thread(target = ListenToClients, args = (client,)).start()
        if len(Clients) >= 2:
            Thread(target = mainServer).start()

        #all debugging code should go here i think
        

initServer()