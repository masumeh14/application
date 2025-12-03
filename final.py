#import madules and classes
import kivy 
import webbrowser
from kivy.app import App
from kivy.uix.label import Label
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager,Screen
from kivy.properties import ObjectProperty
from kivy.uix.popup import Popup
from kivy.core.text import LabelBase
from kivy.graphics import Rectangle,Color
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.config import Config
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.graphics import Line
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
import sqlite3
import os
import socket
import threading

class TeacherTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY,
                teacher TEXT,
                username TEXT,
                file BLOB,
                caption TEXT
            )
        ''')
        self.con.commit()

    def insert_teacher(self, teacher, username):
        self.cur.execute("INSERT OR IGNORE INTO teachers (teacher, username) VALUES (?,?)", (teacher, username))
        self.con.commit()

    def insert_image(self, teacher, username, caption, file_blob):
        self.cur.execute("INSERT INTO teachers (teacher, username, caption, file) VALUES (?,?,?,?)", (teacher, username, caption, file_blob))
        self.con.commit()

    def get_teacher(self, teacher):
        self.cur.execute("SELECT * FROM teachers WHERE teacher=?", (teacher,))
        return self.cur.fetchone()

    def update_teacher(self, teacher, username, caption, file_blob):
        self.cur.execute("UPDATE teachers SET username=?, caption=?, file=? WHERE teacher=?", (username, caption, file_blob, teacher))
        self.con.commit()
class ProfileTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY,
                username TEXT,
                name TEXT,
                age INTEGER,
                university TEXT,
                major TEXT,
                city TEXT,
                password TEXT
            )
        ''')
        self.con.commit()

    def insert_profile(self, username, name, age, university, major, city, password):  # added password parameter
        self.cur.execute("INSERT INTO profiles (username, name, age, university, major, city, password) VALUES (?,?,?,?,?,?,?)", 
                         (username, name, age, university, major, city, password))
        self.con.commit()

class SavedPostsTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS saved_posts (
                id INTEGER PRIMARY KEY,
                post_id TEXT,
                username TEXT,
                filename TEXT,
                caption TEXT,
                pdf_data BLOB,
                teacher TEXT,
                university TEXT,
                major TEXT
            )
        ''')
        self.con.commit()

    def insert_saved_post(self, username, filename, caption, pdf_data, teacher, university, major):
        self.cur.execute('''
            INSERT INTO saved_posts (username, filename, caption, pdf_data, teacher, university, major)
            VALUES (?,?,?,?,?,?,?)
        ''', (username, filename, caption, pdf_data, teacher, university, major))
        self.con.commit()

    def get_saved_post(self, id):
        self.cur.execute("SELECT * FROM saved_posts WHERE id=?", (id,))
        return self.cur.fetchone()

class UniversityTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS university (
                id INTEGER PRIMARY KEY,
                university TEXT,
                file BLOB,
                caption TEXT,
                username TEXT
            )
        ''')
        self.con.commit()

    def insert_university(self, university, username):
        self.cur.execute("INSERT OR IGNORE INTO university (university, username) VALUES (?,?)", (university, username))
        self.con.commit()

    def get_university(self, university):
        self.cur.execute("SELECT * FROM university WHERE university=?", (university,))
        return self.cur.fetchone()

    def update_university(self, university, username, caption, file_blob):
        self.cur.execute("UPDATE university SET username=?, caption=?, file=? WHERE university=?", (username, caption, file_blob, university))
        self.con.commit()

    def insert_image(self, university, image):
        self.cur.execute("INSERT INTO universities (university, image) VALUES (?,?)", (university, image))
        self.con.commit()

class MajorTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS major (
                id INTEGER PRIMARY KEY,
                major TEXT,
                file BLOB,
                caption TEXT,
                username TEXT
            )
        ''')
        self.con.commit()

    def insert_major(self, major, username):
        self.cur.execute("INSERT OR IGNORE INTO major (major, username) VALUES (?,?)", (major, username))
        self.con.commit()

    def get_major(self, major):
        self.cur.execute("SELECT * FROM major WHERE major=?", (major,))
        return self.cur.fetchone()

    def update_major(self, major, username, caption, file_blob):
        self.cur.execute("UPDATE major SET username=?, caption=?, file=? WHERE major=?", (username, caption, file_blob, major))
        self.con.commit()

    def insert_image(self, major, image):
        self.cur.execute("INSERT INTO majors (major, image) VALUES (?,?)", (major, image))
        self.con.commit()

class ChatTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY,
                username TEXT,
                message TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.con.commit()

    def insert_chat(self, username, message):
        self.cur.execute("INSERT INTO chats (username, message) VALUES (?,?)", (username, message))
        self.con.commit()

    def get_chats(self):
        self.cur.execute("SELECT * FROM chats ORDER BY timestamp ASC")
        return self.cur.fetchall()

class UsersTable:
    def __init__(self, con, cur):
        self.con = con
        self.cur = cur

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                name TEXT
            )
        ''')
        self.con.commit()

    def insert_user(self, username, name):
        self.cur.execute("INSERT INTO users (username, name) VALUES (?,?)", (username, name))
        self.con.commit()


def convert_into_binary(file_path_name):
    with open(file_path_name, 'rb') as file:
        binary_data = file.read()
    return binary_data

def read_blob_data(last_updated_entry, table_name, cur):
    try:
        cur.execute('''
            SELECT pdf_data
            FROM {}
            WHERE id =?
        '''.format(table_name), (last_updated_entry,))
        blob_data = cur.fetchone()[0]
        return blob_data
    except:
        print("Failed to read blob data")

def save_pdf_file(blob_data, filename):
    with open(filename, 'wb') as file:
        file.write(blob_data)

def main():
    con = sqlite3.connect('database.db')
    cur = con.cursor()

    users_table = UsersTable(con, cur)
    teacher_table = TeacherTable(con, cur)
    profile_table = ProfileTable(con, cur)
    saved_posts_table = SavedPostsTable(con, cur)
    university_table = UniversityTable(con, cur)
    major_table = MajorTable(con, cur)
    chat_table = ChatTable(con, cur)

    users_table.create_table()
    teacher_table.create_table()
    profile_table.create_table()
    saved_posts_table.create_table()
    university_table.create_table()
    major_table.create_table()
    chat_table.create_table()

    cur.execute('''
        CREATE TRIGGER IF NOT EXISTS insert_profile_trigger
        AFTER INSERT ON users
        FOR EACH ROW
        BEGIN
            INSERT INTO profiles (ID, username, name)
            VALUES (NEW.ID, NEW.username, NEW.name);
        END
    ''')
    cur.execute('''
        CREATE TRIGGER IF NOT EXISTS insert_university_trigger
        AFTER INSERT ON saved_posts
        FOR EACH ROW
        WHEN NEW.university IS NOT NULL
        BEGIN
            INSERT OR IGNORE INTO university (university, username)
            VALUES (NEW.university, NEW.username);
        END
    ''')
    cur.execute('''
        CREATE TRIGGER IF NOT EXISTS insert_major_trigger
        AFTER INSERT ON saved_posts
        FOR EACH ROW
        WHEN NEW.major IS NOT NULL
        BEGIN
            INSERT OR IGNORE INTO major (major, username)
            VALUES (NEW.major, NEW.username);
        END
    ''')
    cur.execute('''
        CREATE TRIGGER IF NOT EXISTS insert_chat_trigger
        AFTER INSERT ON chats
        FOR EACH ROW
        WHEN NEW.username IS NOT NULL
        BEGIN
            INSERT INTO chats (username, message)
            VALUES (NEW.username, NEW.message);
        END
    ''')
    con.commit()

if __name__ == "__main__":
    main()

#create class for background color 
class CanvasWidget1(Widget):
    pass

#create class for icons 
class Base(FloatLayout):
     def __init__(self, **kwargs):
        super(Base, self).__init__(**kwargs)

#create class for circles
class Ellipsekv(GridLayout):
    pass

#create class for line
class CanvasWidget(Widget):
    def __init__(self, **kwargs):
        super(CanvasWidget,self).__init__(**kwargs)
        with self.canvas:
            Line(points=(0,350,2000,350))

#class for spinners
class SampBoxLayout(FloatLayout): 
    pass

#create home window
class HomeWindow(Screen,Base,CanvasWidget1):
#functins for buttons in home window    
    def home(self):
        sm.current='Home'
    def search(self):
        sm.current='Searching'
    def save(self):
        sm.current='Save'
    def profile(self):
        sm.current='Profile'       
    def chatbox(self):
        sm.current='chat'

#create save window
class SaveWindow(Screen,CanvasWidget1):
    #func for back in home window
    def back4(self):
        sm.current='Home'

#class for info page in profile window
class Info(Screen,CanvasWidget1):
    namee=ObjectProperty(None)
    username=ObjectProperty(None)
    age=ObjectProperty(None)
    university=ObjectProperty(None)
    city=ObjectProperty(None)
    major=ObjectProperty(None) 

    #apply change info
    def apply(self):
        self.namee.text=''
        self.username.text=''

    #func for back in profile window
    def back3(self):
        sm.current='Profile'

#create profile window
class ProfileWindow(Screen,CanvasWidget,CanvasWidget1,Ellipsekv):
    namee=ObjectProperty(None)
    username=ObjectProperty(None)

    #func for back in home window
    def back2(self):
        sm.current='Home'

    #func for go to info window    
    def info(self):
        sm.current='Info' 

#function for popup error for username in chatbox
def show_popup(title, content):
    popup = Popup(title=title, content=Label(text=content),
                  size_hint=(None, None), size=(400, 400))
    popup.open()

# for shabake
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 12345
#create chatbox window
class chatWindow(Screen,CanvasWidget1):
    username = ObjectProperty(None)
    message = ObjectProperty(None)
    message_box = ObjectProperty(None)
    scrollview = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super(chatWindow, self).__init__(**kwargs)
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect((SERVER_HOST, SERVER_PORT))
        self.separator_token = "<SEP>"
        threading.Thread(target=self.receive_messages, daemon=True).start()
    # func for send message to the another user
    def send_message(self):
        if self.username.text and self.message.text:
            message = f"{self.username.text}{self.separator_token}{self.message.text}"
            self.client_socket.send(message.encode())
            self.message.text = ''
        else:
            show_popup('Invalid Message', 'Please enter both username and message.')
    
    # func for show massege in chatbox
    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode()
                self.message_box.text += f"{message}\n"
                self.scrollview.scroll_y = 0
            except Exception as e:
                print(f"Error receiving message: {e}")
                break

    #func for back in Home window
    def back(self):
        self.client_socket.close()
        sm.current = 'Home'

#create log in window     
class LoginWindow(Screen,CanvasWidget1):
    username=ObjectProperty(None)
    password=ObjectProperty(None)

    def submit(self):   #function for log in
        if self.username.text!=''  :
            if  self.password.text!='':
                con = sqlite3.connect('database.db')
                cur = con.cursor()
                profile_table = ProfileTable(con, cur)

                # Check if username and password exist in database
                cur.execute("SELECT * FROM profiles WHERE username=? AND password=?", (self.username.text, self.password.text))
                if cur.fetchone():
                    self.reset()
                    sm.current='Home'
                else:
                    invalidLogin()   #function for popup error
            else:
                invalidLogin()
        else:
            invalidLogin()

    #function for switch to sign up window    
    def sign(self):
        self.reset()
        sm.current='SignUp'

    #function for to empty pass and username
    def reset(self):
        self.password.text = ""
        self.username.text = ""

    #func for the user guide
    def open_html_file(self):
        html_file_path = os.path.abspath('example.html')
        webbrowser.open(f'file://{html_file_path}')
    
        
#create sign up window
class SignUpWindow(Screen,CanvasWidget1):
    username=ObjectProperty(None)
    password1=ObjectProperty(None)
    namee=ObjectProperty(None)

    #function for sign up
    def sign(self):
        if self.username.text!='' and self.namee.text!=''  :
            if  self.password1.text!='':
                con = sqlite3.connect('database.db')
                cur = con.cursor()
                profile_table = ProfileTable(con, cur)

                # Insert profile into profiles table
                profile_table.insert_profile(self.username.text, self.namee.text, 0, '', '', '', self.password1.text)

                self.reset()
                sm.current='Home'
            else:
                invalidForm()
        else:
            invalidForm()

    def reset(self):
        self.password1.text = ""
        self.username.text = ""
        self.namee.text = ""

#create search window
class SearchWindow(Screen,CanvasWidget1,SampBoxLayout):
    post=ObjectProperty(None)
    major=ObjectProperty(None)
    university=ObjectProperty(None)
    teacher=ObjectProperty(None)

    #func for select spinners and switch in corresponding window 
    def on_spiner(self,value):
        if value=='Danial Mirizadeh':
            sm.current='teacher1_screen'
        if value=='Computer Science':
            sm.current='major1_screen'
        if value=='Mohaghegh Ardabili':
            sm.current='uni1_screen'
    #func for back in home window        
    def back5(self):
        sm.current='Home'

#create class for first teacher in spinner
class Teacher1Screen(Screen,CanvasWidget1,Ellipsekv):

    #func for go to comment window in first teacher profile 
    def comments(self):
        sm.current='comment_screen_t1'
    def add_image(self):
        sm.current='add_image_screen'

    def all_image(self):
        sm.current='all_image'

    #func for back in search window    
    def back6(self):
        sm.current='Searching'

#create class for first uni in spinner
class Uni1Screen(Screen,CanvasWidget1,Ellipsekv):

    #func for go to comment window in first uni profile
    def comments(self):
        sm.current='comment_screen_u1'


    #func for back in search window    
    def back6(self):
        sm.current='Searching'

class add_image_screen(Screen,CanvasWidget1):
    def on_selection(self, instance):
        selection = instance.selection
        if selection:
            image_path = selection[0]
            self.ids.image.source = image_path
    def back6(self):
        sm.current='teacher1_screen'
    def send(self):
        image_chosen=self.ids.image.source
        self.ids.image.source=''
class all_image(Screen,CanvasWidget1):
    def back6(self):
        sm.current='teacher1_screen'



class add_image_screen_major(Screen,CanvasWidget1):
    def on_selection(self, instance):
        selection = instance.selection
        if selection:
            image_path = selection[0]
            self.ids.image.source = image_path
    def back6(self):
        sm.current='teacher1_screen'
    def send(self):
        image_chosen=self.ids.image.source
        self.ids.image.source=''
class all_image_mojor(Screen,CanvasWidget1):
    def back6(self):
        sm.current='teacher1_screen'





#create class for first major in spinner
class Major1Screen(Screen,CanvasWidget1,Ellipsekv):

    #func for go to comment window in first major profile
    def comments(self):
        sm.current='comment_screen_m1'

    def add_image_screen_major(self):
        sm.current='add_image_screen_major'

    def all_image_major(self):
        sm.current='all_image_major'

    #func for back in search window    
    def back6(self):
        sm.current='Searching'


class add_image_screen_major(Screen,CanvasWidget1):
    def on_selection(self, instance):
        selection = instance.selection
        if selection:
            image_path = selection[0]
            self.ids.image.source = image_path
    def back6(self):
        sm.current='major1_screen'
    def send(self):
        image_chosen=self.ids.image.source
        self.ids.image.source=''

class all_image_major(Screen,CanvasWidget1):
    def back6(self):
        sm.current='major1_screen'









#create class for comment window for first teacher in spinner 
class comment_screen_teacher1(Screen,CanvasWidget1):
    teacher1=ObjectProperty(None)
    comment=ObjectProperty(None)

    def __init__(self, **kwargs):
        super(comment_screen_teacher1, self).__init__(**kwargs)
        self.con = sqlite3.connect('database.db')
        self.cur = self.con.cursor()
        self.teacher_table = TeacherTable(self.con, self.cur)
        self.profile_table = ProfileTable(self.con, self.cur)

    def back7(self):
        sm.current='teacher1_screen'
    def send_comment(self):
        comment=self.teacher1.text
        self.comment.text+= f"You: {comment}\n"
        self.teacher1.text=''

        # Get the current username from the profile table
        self.cur.execute("SELECT username FROM profiles")
        username = self.cur.fetchone()[0]

        self.teacher_table.insert_teacher(comment, username)

#create class for comment window for first uni in spinner
class comment_screen_uni1(Screen,CanvasWidget1):
    university1=ObjectProperty(None)
    comment=ObjectProperty(None)

    def __init__(self, **kwargs):
        super(comment_screen_uni1, self).__init__(**kwargs)
        self.con = sqlite3.connect('database.db')
        self.cur = self.con.cursor()
        self.university_table = UniversityTable(self.con, self.cur)
        self.profile_table = ProfileTable(self.con, self.cur)

    def back8(self):
        sm.current='uni1_screen'
    def send_comment(self):
        comment=self.university1.text
        self.comment.text+= f"You: {comment}\n"
        self.university1.text=''

        # Get the current username from the profile table
        self.cur.execute("SELECT username FROM profiles")
        username = self.cur.fetchone()[0]

        self.university_table.insert_university(comment, username)

#create class for comment window for first major in spinner
class comment_screen_major1(Screen,CanvasWidget1):
    major1=ObjectProperty(None)
    comment=ObjectProperty(None)

    def __init__(self, **kwargs):
        super(comment_screen_major1, self).__init__(**kwargs)
        self.con = sqlite3.connect('database.db')
        self.cur = self.con.cursor()
        self.major_table = MajorTable(self.con, self.cur)
        self.profile_table = ProfileTable(self.con, self.cur)

    def back9(self):
        sm.current='major1_screen'
    def send_comment(self):
        comment=self.major1.text
        self.comment.text+= f"You: {comment}\n"
        self.major1.text=''

        # Get the current username from the profile table
        self.cur.execute("SELECT username FROM profiles")
        username = self.cur.fetchone()[0]

        self.major_table.insert_major(comment, username)

#class for switch in windows
class WindowManager(ScreenManager):
    pass

#functions for popup error
def invalidLogin():
   
    pop = Popup(title='Invalid Login',
                  content=Label(text='Invalid username or password.'),
                  size_hint=(None, None), size=(400, 400))
    pop.open()

def invalidForm():
    
    pop = Popup(title='Invalid Sign In',
                  content=Label(text='Invalid username or password.'),
                  size_hint=(None, None), size=(400, 400))
    pop.open()
def invalidmasseg():
    pop = Popup(title='Invalid username',
                  content=Label(text='you are not entry in username yet or not exsist this user.'),
                  size_hint=(None, None), size=(550, 550))
    pop.open()

#for load kivy code file
kv = Builder.load_file("ke2.kv")

#add windows for ease of switching and displaying them 
sm = WindowManager()
screens = [
    LoginWindow(name="login"),
    SignUpWindow(name="SignUp"),
    HomeWindow(name='Home'),
    chatWindow(name='chat'),
    SaveWindow(name="Save"),
    ProfileWindow(name='Profile'),
    Info(name='Info'),
    SearchWindow(name='Searching'),
    Teacher1Screen(name='teacher1_screen'),
    Uni1Screen(name='uni1_screen'),
    Major1Screen(name='major1_screen'),
    comment_screen_teacher1(name='comment_screen_t1'),
    comment_screen_uni1(name='comment_screen_u1'),
    comment_screen_major1(name='comment_screen_m1'),
    add_image_screen(name='add_image_screen'),
    all_image(name='all_image'),
    add_image_screen_major(name='add_image_screen_major'),
    all_image_major(name='all_image_major')
]
for screen in screens:
    sm.add_widget(screen)

#for run programm 
class ke2App(App):
    def build(self):
        return sm

if __name__ == "__main__":
    ke2App().run()