#########################
# GLOBAL VARIABLES USED #
#########################
import pymysql
ai_name = 'Yourcare.'.lower()
EXIT_COMMANDS = ['bye', 'exit', 'quit', 'shut down', 'shutdown']

rec_email, rec_phoneno = "", ""
WAEMEntry = None

avatarChoosen = 0
choosedAvtrImage = None

botChatTextBg = "#007cc7"
botChatText = "white"
userChatTextBg = "#4da8da"

chatBgColor = '#12232e'
background = '#203647'
textColor = 'white'
AITaskStatusLblBG = '#203647'
KCS_IMG = 1  # 0 for light, 1 for dark
voice_id = 0  # 0 for female, 1 for male
ass_volume = 1  # max volume
ass_voiceRate = 200  # normal voice rate

####################################### IMPORTING MODULES ###########################################
""" User Created Modules """
try:
    import normal_chat
    import app_control
    import web_scrapping
    import todo_handler
    from dotenv import load_dotenv

    load_dotenv()
except Exception as e:
    raise e

""" System Modules """
try:
    import os
    import speech_recognition as sr
    import pyttsx3
    from tkinter import *
    from tkinter import ttk
    from tkinter import messagebox
    from tkinter import colorchooser
    from PIL import Image, ImageTk
    from time import sleep
    from threading import Thread
except Exception as e:
    print(e)

########################################## BOOT UP WINDOW ###########################################


def ChangeSettings(write=False):
    import pickle
    global background, textColor, chatBgColor, voice_id, ass_volume, ass_voiceRate, AITaskStatusLblBG, KCS_IMG, botChatTextBg, botChatText, userChatTextBg
    setting = {'background': background,
               'textColor': textColor,
               'chatBgColor': chatBgColor,
               'AITaskStatusLblBG': AITaskStatusLblBG,
               'KCS_IMG': KCS_IMG,
               'botChatText': botChatText,
               'botChatTextBg': botChatTextBg,
               'userChatTextBg': userChatTextBg,
               'voice_id': voice_id,
               'ass_volume': ass_volume,
               'ass_voiceRate': ass_voiceRate
               }
    if write:
        with open('userData/settings.pck', 'wb') as file:
            pickle.dump(setting, file)
        return
    try:
        with open('userData/settings.pck', 'rb') as file:
            loadSettings = pickle.load(file)
            background = loadSettings['background']
            textColor = loadSettings['textColor']
            chatBgColor = loadSettings['chatBgColor']
            AITaskStatusLblBG = loadSettings['AITaskStatusLblBG']
            KCS_IMG = loadSettings['KCS_IMG']
            botChatText = loadSettings['botChatText']
            botChatTextBg = loadSettings['botChatTextBg']
            userChatTextBg = loadSettings['userChatTextBg']
            voice_id = loadSettings['voice_id']
            ass_volume = loadSettings['ass_volume']
            ass_voiceRate = loadSettings['ass_voiceRate']
    except Exception as e:
        pass


if os.path.exists('userData/settings.pck') == False:
    ChangeSettings(True)


def changeTheme():
    global background, textColor, AITaskStatusLblBG, KCS_IMG, botChatText, botChatTextBg, userChatTextBg, chatBgColor
    background, textColor, AITaskStatusLblBG, KCS_IMG = "#203647", "white", "#203647", 1
    cbl['image'] = cblDarkImg
    kbBtn['image'] = kbphDark
    AITaskStatusLbl['bg'] = AITaskStatusLblBG
    botChatText, botChatTextBg, userChatTextBg = "white", "#007cc7", "#4da8da"
    chatBgColor = "#12232e"
    root['bg'], root2['bg'] = background, background
    chat_frame['bg'], root1['bg'] = chatBgColor, chatBgColor
    ChangeSettings(True)


############################################ SET UP VOICE ###########################################
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[voice_id].id)  # male
    engine.setProperty('volume', ass_volume)
except Exception as e:
    print(e)


####################################### SET UP TEXT TO SPEECH #######################################
def speak(text, display=False, icon=False):
    AITaskStatusLbl['text'] = 'Speaking...'
    if icon:
        Label(chat_frame, image=botIcon, bg=chatBgColor).pack(
            anchor='w', pady=0)
    if display:
        attachTOframe(text, True)
    print('\n'+ai_name.upper()+': '+text)
    try:
        engine.say(text)
        engine.runAndWait()
    except:
        print("Try not to type more...")

####################################### SET UP SPEECH TO TEXT #######################################


def record(clearChat=True, iconDisplay=True):
    print('\nListening...')
    AITaskStatusLbl['text'] = 'Listening...'
    r = sr.Recognizer()
    r.dynamic_energy_threshold = False
    r.energy_threshold = 4000
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)
        said = ""
        try:
            AITaskStatusLbl['text'] = 'Processing...'
            said = r.recognize_google(audio)
            print(f"\nUser said: {said}")
            if clearChat:
                clearChatScreen()
            if iconDisplay:
                Label(chat_frame, image=userIcon, bg=chatBgColor).pack(
                    anchor='e', pady=0)
            attachTOframe(said)
        except Exception as e:
            print(e)
            if "connection failed" in str(e):
                speak("Your System is Offline...", True, True)
            return 'None'
    return said.lower()


def voiceMedium():
    while True:
        query = record()
        if query == 'None':
            continue
        if isContain(query, EXIT_COMMANDS):
            speak('Shutting down the System. Good Bye "!" ', True, True)
            break
        else:
            main(query.lower())
    app_control.Win_Opt('close')


def keyboardInput(e):
    user_input = UserField.get().lower()
    if user_input != "":
        clearChatScreen()
        if isContain(user_input, EXIT_COMMANDS):
            speak("Shutting down the System. Good Bye '!' ", True, True)
        else:
            Label(chat_frame, image=userIcon, bg=chatBgColor).pack(
                anchor='e', pady=0)
            attachTOframe(user_input.capitalize())
            Thread(target=main, args=(user_input,)).start()
        UserField.delete(0, END)

###################################### TASK/COMMAND HANDLER #########################################


def isContain(txt, lst):
    for word in lst:
        if word in txt:
            return True
    return False


conn = pymysql.connect(
    host='localhost',
    user='root',
    password="Sep032020!",
    db='chat',
)
cur = conn.cursor()
sql = "create table IF NOT EXISTS chatbot(SID int auto_increment primary key ,keyword text ,responses text)"
cur.execute(sql)


def main(text):
    def add():
        sql = "INSERT INTO chatbot (SID,keyword,responses) VALUES (NULL,%s,%s)"
        val = (keyword, responses)
        cur.execute(sql, val)
        account = cur.fetchone()
        print(account)
        conn.commit()

    if isContain(text, ['add to database', 'add to db']):
        speak("what is your keyword?")
        keyword = record()
        print(keyword)
        speak("what is response sentence?")
        responses = record()
        print(responses)
        add()
        speak("Alright, I added to your list", True)

    if 'list' in text:
        if isContain(text, ['add', 'create', 'make']):
            speak("What do you want to add?", True, True)
            item = record(False, False)
            todo_handler.toDoList(item)
            speak("Alright, I added to your list", True)
            return item
        if isContain(text, ['show', 'my list']):
            items = todo_handler.showtoDoList()
            if len(items) == 1:
                speak(items[0], True, True)
                return items
            attachTOframe('\n'.join(items), True)
            for i in items:
                print(i)
                speak(i)
            return items

    if isContain(text, ['battery', 'system info']):
        result = app_control.OSHandler(text)
        if len(result) == 2:
            speak(result[0], True, True)
            attachTOframe(result[1], True)
        else:
            speak(result, True, True)
        return

    if 'volume' in text:
        app_control.volumeControl(text)
        Label(chat_frame, image=botIcon, bg=chatBgColor).pack(
            anchor='w', pady=0)
        attachTOframe('Volume Settings Changed', True)
        return

    if 'whatsapp' in text:
        speak("Sure ..", True, True)
        speak('Whom do you want to send the message?', True)
        WAEMPOPUP("WhatsApp", "Phone Number")
        attachTOframe(rec_phoneno)
        speak('What is the message?', True)
        message = record(False, False)
        Thread(target=web_scrapping.sendWhatsapp,
               args=(rec_phoneno, message,)).start()
        speak("Message is on the way. Do not move away from the screen.")
        attachTOframe("Message Sent", True)
        return message

    if 'email' in text:
        speak('Whom do you want to send the email?', True, True)
        WAEMPOPUP("Email", "E-mail Address")
        attachTOframe(rec_email)
        speak('What is the Subject?', True)
        subject = record(False, False)
        speak('What message you want to send ?', True)
        message = record(False, False)
        Thread(target=web_scrapping.email, args=(
            rec_email, message, subject,)).start()
        speak('Email has been Sent', True)
        return message

    if isContain(text, ['covid', 'virus']):
        result = web_scrapping.covid(text)
        if 'str' in str(type(result)):
            speak(result, True, True)
            return
        speak(result[0], True, True)
        result = '\n'.join(result[1])
        attachTOframe(result, True)
        return result

    if isContain(text, ['youtube', 'video']):
        speak("Ok , here a video for you...", True, True)
        try:
            speak(web_scrapping.youtube(text), True)
        except Exception as e:
            print(e)
            speak("Desired Result Not Found", True)
        return

    if isContain(text, ['search', 'image']):
        if 'image' in text and 'show' in text:
            Thread(target=showImages, args=(text,)).start()
            speak('Here are the images...', True, True)
            return
        speak(web_scrapping.googleSearch(text), True, True)
        return

    if isContain(text, ['map', 'direction']):
        if "direction" in text:
            speak('What is your starting location?', True, True)
            startingPoint = record(False, False)
            speak("Ok , Where you want to go?", True)
            destinationPoint = record(False, False)
            speak("Ok , Getting Directions...", True)
            try:
                distance = web_scrapping.giveDirections(
                    startingPoint, destinationPoint)
                speak('You have to cover a distance of ' + distance, True)
            except:
                speak("I think location is not proper, Try Again!")
        else:
            web_scrapping.maps(text)
            speak('Here you go...', True, True)
        return

    if "joke" in text:
        speak('Here is a joke...', True, True)
        speak(web_scrapping.jokes(), True)
        return

    if isContain(text, ['news']):
        speak('Getting the latest news...', True, True)
        headlines, headlineLinks = web_scrapping.latestNews(2)
        for head in headlines:
            speak(head, True)
        speak('Do you want to read the full news?', True)
        text = record(False, False)
        if isContain(text, ["no", "don't"]):
            speak("No Problem ", True)
        else:
            speak("Ok , Opening browser...", True)
            web_scrapping.openWebsite('https://indianexpress.com/latest-news/')
            speak("You can now read the full news from this website.")
        return

    if isContain(text, ['weather']):
        data = web_scrapping.weather()
        speak('', False, True)
        showSingleImage("weather", data[:-1])
        speak(data[-1])
        return

    if isContain(text, ['screenshot']):
        Thread(target=app_control.Win_Opt, args=('screenshot',)).start()
        speak("Screen Shot Taken", True, True)
        return

    if isContain(text, ['window', 'close that']):
        app_control.Win_Opt(text)
        return

    if isContain(text, ['object', 'guide me']):
        import distance.main
        main.guide()

    if isContain(text, ['setting']):
        raise_frame(root2)
        clearChatScreen()
        return

    if isContain(text, ['wiki', 'who is']):
        Thread(target=web_scrapping.downloadImage, args=(text, 1,)).start()
        speak('Searching...', True, True)
        result = web_scrapping.wikiResult(text)
        showSingleImage('wiki')
        speak(result, True)
        return

    if isContain(text, ['time', 'date']):
        speak(normal_chat.chat(text), True, True)
        return

    if 'my name' in text:
        speak('Your name is, ', True, True)
        return

    if isContain(text, ['voice']):
        global voice_id
        try:
            if 'female' in text:
                voice_id = 0
            elif 'male' in text:
                voice_id = 1
            else:
                if voice_id == 0:
                    voice_id = 1
                else:
                    voice_id = 0
            engine.setProperty('voice', voices[voice_id].id)
            ChangeSettings(True)
        except Exception as e:
            print(e)
        return

    if isContain(text, ['morning', 'evening', 'noon']) and 'good' in text:
        speak(normal_chat.chat("good"), True, True)
        return

    result = normal_chat.reply(text)
    if result != "None":
        speak(result, True, True)

    if text:
        speech = text
        # print(speech)
        acc = 0
        if cur.execute("SELECT * FROM chatbot WHERE keyword=%s ", (speech)):
            cur.execute("SELECT * FROM chatbot WHERE keyword=%s ", (speech))
            account = cur.fetchone()
            speak(account[2])
            acc = len(account[2])+acc
        else:
            acc = 0
            lists = list(speech.split(" "))
            for i in lists:
                if cur.execute("SELECT * FROM chatbot WHERE keyword=%s ", (i)):
                    cur.execute("SELECT * FROM chatbot WHERE keyword=%s ", (i))
                    account = cur.fetchone()
                    speak(account[2])
                    acc = acc+1

    # Define the contacts variable
    contacts = []

    # Function to add contacts to the notify contacts list
    def add_contact(name, phone_number):
        contact = {'name': name, 'phone_number': phone_number}
        contacts.append(contact)
        print(
            "Added {name} to the notify contacts list with phone number {phone_number}")

    if isContain(text, ['add contact']):
        speak("What is the name of the contact?")
        name = record()
        print(name)
        speak("What is the phone number of the contact?")
        phone_number = record()
        print(phone_number)
        add_contact(name, phone_number)
        speak("Alright, I added the contact to the notify contacts list.", True)
        return

##################################### DELETE USER ACCOUNT #########################################


def attachTOframe(text, bot=False):
    if bot:
        botchat = Label(chat_frame, text=text, bg=botChatTextBg, fg=botChatText,
                        justify=LEFT, wraplength=250, font=('Montserrat', 12, 'bold'))
        botchat.pack(anchor='w', ipadx=5, ipady=5, pady=5)
    else:
        userchat = Label(chat_frame, text=text, bg=userChatTextBg, fg='white',
                         justify=RIGHT, wraplength=250, font=('Montserrat', 12, 'bold'))
        userchat.pack(anchor='e', ipadx=2, ipady=2, pady=5)


def clearChatScreen():
    for wid in chat_frame.winfo_children():
        wid.destroy()

### SWITCHING BETWEEN FRAMES ###


def raise_frame(frame):
    frame.tkraise()
    clearChatScreen()


################# SHOWING DOWNLOADED IMAGES ###############
img0, img1, img2, img3, img4 = None, None, None, None, None


def showSingleImage(type, data=None):
    global img0, img1, img2, img3, img4
    try:
        img0 = ImageTk.PhotoImage(Image.open(
            'Downloads/0.jpg').resize((90, 110), Image.ANTIALIAS))
    except:
        pass
    img1 = ImageTk.PhotoImage(Image.open(
        'assets/images/heads.jpg').resize((220, 200), Image.ANTIALIAS))
    img2 = ImageTk.PhotoImage(Image.open(
        'assets/images/tails.jpg').resize((220, 200), Image.ANTIALIAS))
    img4 = ImageTk.PhotoImage(Image.open('assets/images/WeatherImage.png'))

    if type == "weather":
        weather = Frame(chat_frame)
        weather.pack(anchor='w')
        Label(weather, image=img4, bg=chatBgColor).pack()
        Label(weather, text=data[0], font=(
            'Arial Bold', 45), fg='white', bg='#3F48CC').place(x=65, y=45)
        Label(weather, text=data[1], font=('Montserrat', 15),
              fg='white', bg='#3F48CC').place(x=78, y=110)
        Label(weather, text=data[2], font=('Montserrat', 10),
              fg='white', bg='#3F48CC').place(x=78, y=140)
        Label(weather, text=data[3], font=('Arial Bold', 12),
              fg='white', bg='#3F48CC').place(x=60, y=160)

    elif type == "wiki":
        Label(chat_frame, image=img0, bg='#EAEAEA').pack(anchor='w')
    elif type == "head":
        Label(chat_frame, image=img1, bg='#EAEAEA').pack(anchor='w')
    elif type == "tail":
        Label(chat_frame, image=img2, bg='#EAEAEA').pack(anchor='w')
    else:
        img3 = ImageTk.PhotoImage(Image.open(
            'assets/images/dice/'+type+'.jpg').resize((200, 200), Image.ANTIALIAS))
        Label(chat_frame, image=img3, bg='#EAEAEA').pack(anchor='w')


def showImages(query):
    global img0, img1, img2, img3
    web_scrapping.downloadImage(query)
    w, h = 150, 110
    # Showing Images
    imageContainer = Frame(chat_frame, bg='#EAEAEA')
    imageContainer.pack(anchor='w')
    # loading images
    img0 = ImageTk.PhotoImage(Image.open(
        'Downloads/0.jpg').resize((w, h), Image.ANTIALIAS))
    img1 = ImageTk.PhotoImage(Image.open(
        'Downloads/1.jpg').resize((w, h), Image.ANTIALIAS))
    img2 = ImageTk.PhotoImage(Image.open(
        'Downloads/2.jpg').resize((w, h), Image.ANTIALIAS))
    img3 = ImageTk.PhotoImage(Image.open(
        'Downloads/3.jpg').resize((w, h), Image.ANTIALIAS))
    # Displaying
    Label(imageContainer, image=img0, bg='#EAEAEA').grid(row=0, column=0)
    Label(imageContainer, image=img1, bg='#EAEAEA').grid(row=0, column=1)
    Label(imageContainer, image=img2, bg='#EAEAEA').grid(row=1, column=0)
    Label(imageContainer, image=img3, bg='#EAEAEA').grid(row=1, column=1)


############################# WAEM - WhatsApp Email ##################################
def sendWAEM():
    global rec_phoneno, rec_email
    data = WAEMEntry.get()
    rec_email, rec_phoneno = data, data
    WAEMEntry.delete(0, END)
    app_control.Win_Opt('close')


def send(e):
    sendWAEM()


def WAEMPOPUP(Service='None', rec='Reciever'):
    global WAEMEntry
    PopUProot = Tk()
    PopUProot.title(f'{Service} Service')
    PopUProot.configure(bg='white')

    if Service == "WhatsApp":
        PopUProot.iconbitmap("assets/images/whatsapp.ico")
    else:
        PopUProot.iconbitmap("assets/images/email.ico")
    w_width, w_height = 410, 200
    s_width, s_height = PopUProot.winfo_screenwidth(), PopUProot.winfo_screenheight()
    x, y = (s_width/2)-(w_width/2), (s_height/2)-(w_height/2)
    # center location of the screen
    PopUProot.geometry('%dx%d+%d+%d' % (w_width, w_height, x, y-30))
    Label(PopUProot, text=f'Reciever {rec}', font=(
        'Arial', 16), bg='white').pack(pady=(20, 10))
    WAEMEntry = Entry(PopUProot, bd=10, relief=FLAT, font=(
        'Arial', 12), justify='center', bg='#DCDCDC', width=30)
    WAEMEntry.pack()
    WAEMEntry.focus()

    SendBtn = Button(PopUProot, text='Send', font=('Arial', 12),
                     relief=FLAT, bg='#14A769', fg='white', command=sendWAEM)
    SendBtn.pack(pady=20, ipadx=10)
    PopUProot.bind('<Return>', send)
    PopUProot.mainloop()

#####################################  MAIN GUI ####################################################

#### SPLASH/LOADING SCREEN ####


def progressbar():
    s = ttk.Style()
    s.theme_use('clam')
    s.configure("white.Horizontal.TProgressbar",
                foreground='white', background='white')
    progress_bar = ttk.Progressbar(splash_root, style="white.Horizontal.TProgressbar",
                                   orient="horizontal", mode="determinate", length=303)
    progress_bar.pack()
    splash_root.update()
    progress_bar['value'] = 0
    splash_root.update()

    while progress_bar['value'] < 100:
        progress_bar['value'] += 5
        splash_percentage_label['text'] = str(progress_bar['value']) + ' %'
        splash_root.update()
        sleep(0.1)


def destroySplash():
    splash_root.destroy()


if __name__ == '__main__':
    splash_root = Tk()
    splash_root.configure(bg='#3895d3')
    splash_root.overrideredirect(True)
    splash_label = Label(splash_root, text="Processing...", font=(
        'montserrat', 15), bg='#3895d3', fg='white')
    splash_label.pack(pady=40)
    splash_percentage_label = Label(splash_root, text="0 %", font=(
        'montserrat', 15), bg='#3895d3', fg='white')
    splash_percentage_label.pack(pady=(0, 10))
    w_width, w_height = 400, 200
    s_width, s_height = splash_root.winfo_screenwidth(), splash_root.winfo_screenheight()
    x, y = (s_width/2)-(w_width/2), (s_height/2)-(w_height/2)
    splash_root.geometry('%dx%d+%d+%d' % (w_width, w_height, x, y-30))

    progressbar()
    splash_root.after(10, destroySplash)
    splash_root.mainloop()

    root = Tk()
    root.title('yourcare')
    w_width, w_height = 400, 650
    s_width, s_height = root.winfo_screenwidth(), root.winfo_screenheight()
    x, y = (s_width/2)-(w_width/2), (s_height/2)-(w_height/2)
    # center location of the screen
    root.geometry('%dx%d+%d+%d' % (w_width, w_height, x, y-30))
    root.configure(bg=background)
    root.pack_propagate(0)

    root1 = Frame(root, bg=chatBgColor)
    root2 = Frame(root, bg=background)
    root3 = Frame(root, bg=background)

    for f in (root1, root2, root3):
        f.grid(row=0, column=0, sticky='news')

    ################################
    ########  CHAT SCREEN  #########
    ################################

    # Chat Frame
    chat_frame = Frame(root1, width=380, height=551, bg=chatBgColor)
    chat_frame.pack(padx=10)
    chat_frame.pack_propagate(0)

    bottomFrame1 = Frame(root1, bg='#dfdfdf', height=100)
    bottomFrame1.pack(fill=X, side=BOTTOM)
    VoiceModeFrame = Frame(bottomFrame1, bg='#dfdfdf')
    VoiceModeFrame.pack(fill=BOTH)
    TextModeFrame = Frame(bottomFrame1, bg='#dfdfdf')
    TextModeFrame.pack(fill=BOTH)

    # VoiceModeFrame.pack_forget()
    TextModeFrame.pack_forget()

    cblLightImg = PhotoImage(file='assets/images/centralButton.png')
    cblDarkImg = PhotoImage(file='assets/images/centralButton1.png')
    if KCS_IMG == 1:
        cblimage = cblDarkImg
    else:
        cblimage = cblLightImg
    cbl = Label(VoiceModeFrame, fg='white', image=cblimage, bg='#dfdfdf')
    cbl.pack(pady=17)
    AITaskStatusLbl = Label(VoiceModeFrame, text='    Offline',
                            fg='white', bg=AITaskStatusLblBG, font=('montserrat', 16))
    AITaskStatusLbl.place(x=140, y=32)

    # Keyboard Button
    kbphLight = PhotoImage(file="assets/images/keyboard.png")
    kbphLight = kbphLight.subsample(2, 2)
    kbphDark = PhotoImage(file="assets/images/keyboard1.png")
    kbphDark = kbphDark.subsample(2, 2)
    if KCS_IMG == 1:
        kbphimage = kbphDark
    else:
        kbphimage = kbphLight
    kbBtn = Button(VoiceModeFrame, image=kbphimage, height=30, width=30, bg='#dfdfdf',
                   borderwidth=0, activebackground="#dfdfdf")
    kbBtn.place(x=25, y=30)

    # Mic
    micImg = PhotoImage(file="assets/images/mic.png")
    micImg = micImg.subsample(2, 2)
    micBtn = Button(TextModeFrame, image=micImg, height=30, width=30, bg='#dfdfdf',
                    borderwidth=0, activebackground="#dfdfdf")
    micBtn.place(relx=1.0, y=30, x=-20, anchor="ne")

    # Text Field
    TextFieldImg = PhotoImage(file='assets/images/textField.png')
    UserFieldLBL = Label(TextModeFrame, fg='white',
                         image=TextFieldImg, bg='#dfdfdf')
    UserFieldLBL.pack(pady=17, side=LEFT, padx=10)
    UserField = Entry(TextModeFrame, fg='white', bg='#203647', font=(
        'Montserrat', 16), bd=6, width=22, relief=FLAT)
    UserField.place(x=20, y=30)
    UserField.insert(0, "Ask me anything...")
    UserField.bind('<Return>', keyboardInput)

    # User and Bot Icon
    userIcon = PhotoImage(
        file="assets/images/avatars/ChatIcons/a1.png")
    botIcon = PhotoImage(file="assets/images/assistant2.png")
    botIcon = botIcon.subsample(2, 2)

    try:
        # pass
        Thread(target=voiceMedium).start()
    except:
        pass
    try:
        # pass
        Thread(target=web_scrapping.dataUpdate).start()
    except Exception as e:
        print('System is Offline...')

    root.iconbitmap('assets/images/assistant2.ico')
    raise_frame(root1)
    root.mainloop()
