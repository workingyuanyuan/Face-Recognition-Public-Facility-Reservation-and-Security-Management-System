import numpy as np
import cv2, threading, os, shutil
from PIL import Image
import ast
import datetime
import sqls
import winsound
from PySide2.QtWidgets import QApplication, QMessageBox, QTableWidgetItem, QHeaderView, QLabel
from PySide2.QtUiTools import QUiLoader
from PySide2.QtGui import QImage, QPixmap, QIcon
from PySide2.QtCore import Qt

key = 0 #紀錄Main.ui的Webcam開啟/關閉狀態
totalUser = 0 #總住戶人數
faceSamples = []
idlists = [] #住戶索引值(id)
userdic = {} #儲存住戶索引值(id)對應住戶姓名

class MWindow():

    def __init__(self): #讀取系統主介面 並定義各按鈕功能
        self.mui = QUiLoader().load('Main.ui')
        self.mui.setFixedSize(self.mui.width(), self.mui.height())
        self.mui.pushButton1.clicked.connect(self.start)
        self.mui.pushButton2.clicked.connect(self.close)
        self.mui.pushButton3.clicked.connect(self.start2)
        self.mui.trainButton.clicked.connect(self.train)
        self.mui.logButton.clicked.connect(self.log)
        self.mui.ReserveButton.clicked.connect(self.reserve)
        self.mui.ListButton.clicked.connect(self.userlist)

        self.running = False
        self.cameraList = [] # 存放WebcamList，用於實作PC與外接Webcam

        #Face recognition data initialization#
        global totalUser, faceSamples, idlists, userdic

        ### Load & Print system face data ###
        f = open('config/totalUser.txt')
        config_totalUser = f.read()
        totalUser = int(config_totalUser)
        f.close()
        print('totaluser:', totalUser, type(totalUser))

        if os.path.getsize('config/userdic.txt') > 0:
            f = open('config/userdic.txt')
            config_userdic = f.read()
            userdic = ast.literal_eval(config_userdic)
            f.close()
            print('userdic:', userdic, type(userdic))
        ### Load & Print system data ###

        for i in userdic: #Load face data
            if not os.path.isdir('data/' + userdic[i]): #刪除未完成的住戶：照片已刪除，但設定檔仍有紀錄
                print('系統通知: %s 的照片資料夾不存在，請在刪除人臉視窗再刪除一次以完成刪除。' % userdic[i])
            else:
                for ii in os.listdir('data' + '/' + userdic[i]):
                    img = Image.open('data/' + userdic[i] + '/' + ii).convert('L')
                    img_np = np.array(img)
                    #日後可替換其他模型、權重(https://github.com/mitre/biqt-face/tree/master/config/haarcascades) *需連其他Code一同修改*
                    detectorofInit = cv2.CascadeClassifier('haarcascades/haarcascade_frontalface_alt2.xml')
                    facesofInit = detectorofInit.detectMultiScale(img_np)
                    for (x, y, w, h) in facesofInit:
                        faceSamples.append(img_np[y:y + h, x:x + w])
                        idlists.append(i) #與faceSamples置於相同迴圈中 確保兩個List長度匹配
        print('idlists:', idlists, type(idlists))
        #Face recognition data initialization#

        #映射Webcam到Display_Window
        self.start1(0, "Meeting Room", 0)#(camnum, nameandplace, displaymode)  #Default Webcam

    def train(self):
        self.trainwin = TrainWindow()
        self.trainwin.ui.setWindowFlags(Qt.CustomizeWindowHint) #need key value
        self.trainwin.ui.show()

    def log(self):
        self.logwin = LogWindow()
        self.logwin.ui.show() #inquiry log

    def reserve(self):
        self.reservewin = ReserveWindow()
        self.reservewin.ui.show() #inquiry reservation

    def userlist(self):
        self.userlistwin = UserListWindow()
        self.userlistwin.ui.show() #inquiry userlist

    def start(self): #Open Webcam1 Button
        if self.running == True:
            QMessageBox.about(self.mui, 'Error', 'The Webcam is in use!')
        else:
            #self.cam1 = Camera(0, self.mui.display1) #PC_webcam 
            #threading.Thread(target=self.cam1.display).start()
            self.start1(0, "Meeting Room", 0) #Open Webcam1 Button (PC webcam)
            if self.cam1.cap.isOpened():
                self.running = True

    def start2(self): #Open Webcam2 Button
        if self.running == True:
            QMessageBox.about(self.mui, 'Error', 'The Webcam is in use!')
        else:
            #self.cam1 = Camera(0, self.mui.display1) #PC_webcam 
            #threading.Thread(target=self.cam1.display).start()
            self.start1(1, "gym", 0) #Open Webcam2 Button (GoPro)
            if self.cam1.cap.isOpened():
                self.running = True

    def start1(self, camnum, cameraNamePlace, displaymode): #系統初始化、訓練介面的Webcam開啟功能
        global key
        if self.running == True:
            QMessageBox.about(self.mui, 'Error', 'The Webcam is in use!')
        elif camnum in self.cameraList:
            QMessageBox.about(self.mui, 'Error', f'Webcam{camnum}is busy.')
        else:
            if camnum == 0:
                key = 1  #Main.ui.diplay is in use
            self.cam1 = Camera(camnum, self.mui.display1)
            self.cam1.displayMode = displaymode
            if cameraNamePlace != '':
                self.cam1.nameAndLocation = cameraNamePlace
            ###切換人臉辨識、檢測、純攝影機模式###
            if displaymode == 0:
                threading.Thread(target=self.cam1.display).start()
            if self.cam1.cap.isOpened():
                self.running = True
                self.cameraList.append(camnum)

    def close(self): #管理員手動關閉
        if self.running == True:
            if self.cam1.camnum in self.cameraList:
                self.cameraList.remove(self.cam1.camnum)
            self.mui.display1.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片
            self.cam1.close()
            print('close')
            self.running = False

    def close1(self): #系統自動判斷
        if self.running == True:
            if self.cam1.camnum in self.cameraList:
                self.cameraList.remove(self.cam1.camnum)
            self.cam1.close()
            print('close')
            self.running = False
            self.mui.display1.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片
        else:
            QMessageBox.about(self.mui, 'Error', 'Window was not open')

class DelFaceWindow():

    def __init__(self):
        #載入qt介面
        self.ui = QUiLoader().load('DelFace.ui')
        self.ui.buttonBox.accepted.connect(self.ok)
        self.ui.buttonBox.rejected.connect(self.cancel)
        for i in userdic: #列出所有住戶姓名
            self.ui.comboBox.addItem(userdic[i])

    def ok(self):
        global totalUser
        global faceSamples
        global idlists
        global userdic
        print('將刪除選定的人臉訓練資料')
        faceTodel = self.ui.comboBox.currentText()
        print(faceTodel)
        if faceTodel == '': #沒有住戶可刪除，否則會刪掉整個data資料夾
            return
        # 刪除MySQL中對應的帳號（最先執行：資料庫出錯時，照片、住戶清單與訓練資料都維持原狀，可再刪除一次）
        sqlofDelface = sqls.Fun()
        sqlofDelface.delFace(faceTodel)
        # 刪除人臉圖檔（資料夾被占用而失敗時，住戶仍在清單中，可再刪除一次）
        if os.path.isdir('data'+'/'+faceTodel):
            shutil.rmtree('data'+'/'+faceTodel)
        # 刪除住戶清單
        for i in list(userdic):
            if userdic[i] == faceTodel:
                userdic.pop(i)
        totalUser = len(userdic) #刪除後id不會重新編號，可能不連續
        # faceSamples、idlists清空
        faceSamples = []
        idlists = []
        # 排除已刪除人臉後，剩餘所有人臉重訓練一次
        for i in userdic:
            if os.path.isdir('data/' + userdic[i]):
                for ii in os.listdir('data' + '/' + userdic[i]):
                    img = Image.open('data/' + userdic[i] + '/' + ii).convert('L')
                    img_np = np.array(img)
                    #日後可替換其他模型、權重(https://github.com/mitre/biqt-face/tree/master/config/haarcascades) *需連先前Code一同修改*
                    detectorofInit = cv2.CascadeClassifier('haarcascades/haarcascade_frontalface_alt2.xml')
                    facesofInit = detectorofInit.detectMultiScale(img_np)
                    for (x, y, w, h) in facesofInit:
                        faceSamples.append(img_np[y:y + h, x:x + w])
                        idlists.append(i) #與faceSamples置於相同迴圈中 確保兩個List長度匹配
        
        tag1 = False
        remeplace1 = ''
        rememode1 = ''
        if mainwindow.running == True:
            tag1 = True
            remecamnum1 = mainwindow.cam1.camnum
            remeplace1 = mainwindow.cam1.nameAndLocation
            rememode1 = mainwindow.cam1.displayMode
            mainwindow.close1()
            mainwindow.running = False
            # 釋放視窗、Webcam 設定為閒置狀態並儲存camnum和Webcam_Name、Display_Mode

        self.recog = cv2.face.LBPHFaceRecognizer_create()
        # Initialize face recognition
        if len(faceSamples) > 0: # 避免 "You'll need more than one sample to learn a model." 問題
            self.recog.train(faceSamples, np.array(idlists))
        else: # 沒有人臉樣本時刪除訓練檔
            shutil.rmtree('model')
            os.mkdir('model')
        # 先儲存模型再儲存設定檔：模型寫入失敗時，設定檔仍保留該住戶與其id，新住戶不會沿用
        if len(faceSamples) > 0: #有人臉樣本才儲存模型
            yml = 'model' + '/' + 'model' + '.yml'
            self.recog.write(yml)
        # Save住戶ID
        f = open('config/idlists.txt', 'w')
        for i in idlists:
            f.write(str(i))
            f.write('\n')
        f.close()
        
        f = open('config/totalUser.txt', 'w')
        f.write(str(totalUser))
        f.close()
        
        f = open('config/userdic.txt', 'w')
        f.write(str(userdic))
        f.close()

        #Restart Webcam
        if tag1 == True:
            mainwindow.start1(remecamnum1, remeplace1, rememode1)

    def cancel(self):
        print('Push the cancel button')


class TrainWindow():

    def __init__(self):
        global key
        self.ui = QUiLoader().load('Train.ui')
        self.ui.setFixedSize(self.ui.width(), self.ui.height())

        self.ui.pushButton.clicked.connect(self.snap)
        # Button1用於拍攝住戶照片
        self.ui.pushButton2.clicked.connect(self.closeQuit)
        # Button2用於離開視窗
        self.ui.pushButton3.clicked.connect(self.trainModel)
        # Button3用於訓練模型、註冊帳戶
        self.ui.pushButton4.clicked.connect(self.delAll)
        # Button4用於重置訓練模型
        self.ui.pushButton5.clicked.connect(self.delFace)
        # Button5用於刪除人臉

        self.integratedNamePlace = '' # Record Webcam Name
        self.integratedDisplaymode = 0 # Record Webcam ID

        if key != 0: #Main Webcam開啟狀態
            QMessageBox.about(self.ui, 'Warnning', 'Webcam is being used, system will interrupt the Webcam.')
            if key == 1:
                self.integratedNamePlace = mainwindow.cam1.nameAndLocation
                self.integratedDisplaymode = mainwindow.cam1.displayMode
                mainwindow.close1()
                key = 1
                self.TrainWebcam = Camera(0, self.ui.TrainDisplay) #將PC_Webcam顯示在TrainWindow
                self.TrainThread = threading.Thread(target=self.TrainWebcam.WebcamTrainingMode) #Camera下的Face training mode
                self.TrainThread.start()

        if key == 0: #Main Webcam關閉狀態
            key = 2
            self.TrainWebcam = Camera(0, self.ui.TrainDisplay) #將PC_Webcam顯示在TrainWindow
            self.TrainThread = threading.Thread(target=self.TrainWebcam.WebcamTrainingMode) #Camera下的Face training mode
            self.TrainThread.start()
    #定義Button 5
    def delFace(self):
        self.delfacewin = DelFaceWindow()
        self.delfacewin.ui.show()
    #定義Button 4
    def delAll(self):
        self.resetwin = ResetWindow()
        self.resetwin.ui.show()
    #定義Button 3
    def trainModel(self):
        global totalUser
        global userdic
        global faceSamples
        global idlists

        print('Button 3 was pressed')
        # self.face_samples = []
        # self.lists = []
        li = []
        newid = max([*userdic, *idlists], default=0) + 1 #刪除住戶後id可能不連續，不能用totalUser+1；也不可沿用訓練資料中仍有的id
        tag1 = False
        remecamnum1 = ''
        remeplace1 = ''
        rememode1 = ''

        if self.ui.lineEdit.text() == '':
            QMessageBox.about(self.ui, 'Error', 'Please input name!')
        elif self.ui.lineEdit_2.text() == '':
            QMessageBox.about(self.ui, 'Error', 'Please input password!')
        elif not os.path.exists('data/' + self.ui.lineEdit.text()):
            QMessageBox.about(self.ui, 'Error', 'There is no such person in the database.')
        else:        
            #先將MainWindow的Webcam release，避免因執行中Real-Time Webcam占用而沒存到人臉訓練模型            
            if mainwindow.running == True:
                tag1 = True
                remecamnum1 = mainwindow.cam1.camnum
                remeplace1 = mainwindow.cam1.nameAndLocation
                rememode1 = mainwindow.cam1.displayMode
                mainwindow.close1()
                mainwindow.running = False
                # 釋放視窗、Webcam 設定為閒置狀態並儲存camnum和Webcam_Name、Display_Mode

            self.recog = cv2.face.LBPHFaceRecognizer_create()
            # Initialize face recognition
            for i in os.listdir('data/' + self.ui.lineEdit.text()):
                # For ubuntu 22 Test
                # img = cv2.imread('data/' + self.ui.lineEdit.text() + '/' + i)
                img = Image.open('data/' + self.ui.lineEdit.text() + '/' + i).convert('L')

                print('Face image path: ' + 'data/' + self.ui.lineEdit.text() + '/' + i)
                # id = int(i.split('.')[0])
                # self.ids.append(id)
                img_np = np.array(img)
                #日後可替換其他模型、權重(https://github.com/mitre/biqt-face/tree/master/config/haarcascades) *需連先前Code一同修改*
                detectorOfTrain = cv2.CascadeClassifier('haarcascades/haarcascade_frontalface_alt2.xml')
                facesofTrain = detectorOfTrain.detectMultiScale(img_np)

                # li.append(totalUser+1)
                # print(li)

                for (x, y, w, h) in facesofTrain:
                    faceSamples.append(img_np[y:y + h, x:x + w])
                    # 將拍攝下來的圖片加入到List中
                    li.append(newid)
                    #與faceSamples置於相同迴圈中 確保兩個List長度匹配
                    print(li)

            print(len(faceSamples))
            print(type(faceSamples))
            print(type(faceSamples[0]))
            print(type(faceSamples[0][0]))
            idlists = idlists + li
            print(idlists)

            # Save idlists
            f = open('config/idlists.txt', 'w')
            for i in idlists:
                f.write(str(i))
                f.write('\n')
            f.close()

            self.recog.train(faceSamples, np.array(idlists))
            # 先儲存模型，設定檔才不會出現模型中沒有的住戶
            yml = 'model' + '/' + 'model' + '.yml'
            self.recog.write(yml)

            totalUser+=1
            # Save idlists

            f = open('config/totalUser.txt', 'w')
            f.write(str(totalUser))
            f.close()

            userdic[newid] = self.ui.lineEdit.text()
            # Lable 對應 住戶姓名

            # Save userdic
            f = open('config/userdic.txt', 'w')
            f.write(str(userdic))
            f.close()
            # Save userdic

            #註冊功能#
            self.sqlofregister = sqls.Fun()
            usernamelist = []
            for i in self.sqlofregister.getAllusername():
                usernamelist.append(i[0])
            if self.ui.lineEdit.text() not in usernamelist:
                newusername = self.ui.lineEdit.text()
                newpassword = self.ui.lineEdit_2.text()
                self.sqlofregister.register(newusername, newpassword)
                QMessageBox.about(self.ui, 'Registration success', 'username saved to database successfully.')
            else:
                QMessageBox.about(self.ui, 'Error', 'username already exists.')

            #Restart Webcam(For Test)
            if tag1 == True:
                mainwindow.start1(remecamnum1, remeplace1, rememode1)

    #定義Button 2
    def closeQuit(self):
        global key
        self.TrainWebcam.cap.release() #關閉訓練用的Webcam 否則會一直在背景運行
        self.ui.close()
        if key == 1 and mainwindow.running == False:
            mainwindow.start1(0, self.integratedNamePlace, self.integratedDisplaymode)
        elif key == 2:
            key = 0

    def getNewface(self):
        print('系統通知: New face data is being recorded from the Webcam\n' * 3)
        self.sampleNum = 0  # 人臉樣本數
        self.maxSampleNum = 10 # 共拍攝10張人臉樣本

        self.TrainWebcam.cap.release() #關閉訓練用的Real-time Webcam 切換到拍攝模式
        self.ui.TrainDisplay.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片 顯示在TrainWindows

        self.TrainShoot = Camera(0, self.ui.TrainDisplay) #將PC_Webcam顯示在TrainWindow
        self.TrainThreadReal = threading.Thread(target=self.getNewFaceDisplay) #拍攝模式
        self.TrainThreadReal.start()

    def getNewFaceDisplay(self):
        global key

        print('A new thread for face capture has been opened' * 3)
        while self.TrainShoot.cap.isOpened():
            while True:
                ret, img = self.TrainShoot.cap.read()
                if ret and self.sampleNum < self.maxSampleNum:
                    #如果當前圖片樣本數 < 最大圖片樣本數(10)
                    frameResize = cv2.resize(img, (640, 360))
                    img = cv2.cvtColor(frameResize, cv2.COLOR_BGR2GRAY) #GRAY
                    self.faces = self.TrainShoot.detector.detectMultiScale(img, 1.3, 5)
                    '''Haar cascade的工作原理是一種「滑動視窗」的方法，透過在影像中不斷的「滑動偵測視窗」來匹配人臉。
                    因為影像的像素有大有小，影像中的人臉因為遠近不同也會有大有小，所以需要透過參數設定一個縮小的比例，
                    對影像進行逐步縮小來檢測，這個參數設定的越大，計算 速度越快，但可能會錯過了某個大小的人臉。
                    其實可以根據影像的像素值來設定此參數，像素大縮小的速度就可以快一點，通常在1~1.5之間。(取中間值1.3)
                    那麼，經過多次的迭代，實際上會檢測出很多很多個人臉，這一點可以透過把minNeighbors 設為0來驗證。
                    參數的作用就來了，只有其「鄰居」大於等於這個值的結果才認為是正確結果。(此處設5)
                    '''
                    # 框住人臉，加入For迴圈實現Real-time檢測
                    for (x, y, w, h) in self.faces:
                        # 左上角(x,y) 寬 高
                        cv2.rectangle(frameResize, (x, y), (x + w, y + h), (0, 0, 255), thickness=2)
                        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), thickness=2)
                        self.sampleNum = self.sampleNum + 1
                        cv2.imwrite('data' + '/' + self.filepath + '/' + str(self.sampleNum) + '.jpg', img)
                        #於data資料夾下儲存對應的住戶人臉圖片 檔名為1~10.jpg Save為frame 用於faceSamples加載

                    frameResize = cv2.cvtColor(frameResize, cv2.COLOR_BGR2RGB)
                    img = QImage(frameResize.data, frameResize.shape[1],
                                 frameResize.shape[0], frameResize.shape[1]*3, QImage.Format_RGB888)

                    self.TrainShoot.QTLabel.setPixmap(QPixmap.fromImage(img))
                    cv2.waitKey(10)
                else: #拍攝到第10張人臉樣本時
                    self.TrainShoot.cap.release() #Release Webcam
                    print('Webcam released!' * 3)
                    self.sampleNum = 0 #重置人臉樣本數

                    self.ui.TrainDisplay.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片 顯示在TrainWindows
                    if key == 1:
                        mainwindow.start1(0, self.integratedNamePlace, self.integratedDisplaymode)
                    elif key == 2:
                        key = 0
                    print("Release key, 關閉Webcam顯示畫面\n", 'key:', key)

                    break

    #定義Button 1
    def snap(self):
        global key
        if self.ui.lineEdit.text() == '':
            QMessageBox.about(self.ui, 'Error', 'Please input your name!')
        else:
            self.filepath = self.ui.lineEdit.text()
            print("系統通知: The photo button has been pressed. \n" * 3)
            if not os.path.exists('data' + '/' + self.filepath): #如果data資料夾下不存在"住戶姓名"資料夾
                os.mkdir('data' + '/' + self.filepath) #創建住戶資料夾
            else: #如果已經存在此"住戶姓名"資料夾
                shutil.rmtree('data' + '/' + self.filepath) #移除資料夾
                os.mkdir('data' + '/' + self.filepath)#創建住戶資料夾

            self.getNewface()


class ResetWindow():

    def __init__(self):
        self.ui = QUiLoader().load('Reset.ui')
        self.ui.setFixedSize(self.ui.width(), self.ui.height())
        self.ui.buttonBox.accepted.connect(self.yes) #接受
        self.ui.buttonBox.rejected.connect(self.no) #拒絕

    def yes(self):
        global totalUser
        global userdic
        global idlists
        global faceSamples
        userdic = {}
        totalUser = 0
        idlists = []
        faceSamples = []

        print('系統通知: Reset button has been pressed. All files in the "data" and "model" will be deleted and the config will be reset.')
        #移除現有並創建新空資料夾
        shutil.rmtree('data') 
        os.mkdir('data')
        shutil.rmtree('model')
        os.mkdir('model')
        print('totalUser:', totalUser)

        #reset all config
        f = open('config/idlists.txt', 'w')
        f.write('')
        f.close()

        f = open('config/totalUser.txt', 'w')
        f.write('0')
        f.close()

        f = open('config/userdic.txt', 'w')
        f.write('')
        f.close()

        #reset SQL login table
        sqlofLogin = sqls.Fun()
        sqlofLogin.resetFaceDB()

    def no(self):
        print('系統通知: Reset operation was not confirmed and reset operation will be cancelled.')

class LogWindow():
    def __init__(self):
        self.ui = QUiLoader().load('Log.ui')
        self.ui.setFixedSize(self.ui.width(), self.ui.height())
        self.ui.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.ui.pushButton.clicked.connect(self.inquiryDB)
        self.ui.pushButton2.clicked.connect(self.clearDB)

        #當下時間
        nowdatetime = str(datetime.datetime.now()).split('.')[0]
        nowdatetime = datetime.datetime.strptime(nowdatetime, '%Y-%m-%d %H:%M:%S')
        print('Datetime: ',nowdatetime,'Type: ',type(nowdatetime))
        #顯示當下時間
        self.ui.dateTimeEdit1.setDateTime(nowdatetime)
        self.ui.dateTimeEdit2.setDateTime(nowdatetime)

        #MySQL funcitons
        self.sqlofLog = sqls.Fun()

        #從資料庫獲取所有住戶姓名
        allname = self.sqlofLog.getAllname()  
        #加入到qt姓名框
        for i in allname:
            self.ui.comboBox2.addItem(i[0])
        #從資料庫獲取所有地點
        allplace = self.sqlofLog.getAllplace() 
        #加入到qt地點框
        for i in allplace:
            self.ui.comboBox.addItem(i[0])

        results = self.sqlofLog.tableWidgetDisplay() #最近50筆資料
        x = 0
        for i in results:
            y = 0
            row_count = self.ui.tableWidget.rowCount()  #return current row
            self.ui.tableWidget.insertRow(row_count)  #insert last row data
            for ii in i:
                self.ui.tableWidget.setItem(x, y, QTableWidgetItem(str(results[x][y])))
                y += 1
            x += 1

    ###log功能實現###
    def clearDB(self):
        self.sqlofLog.resetDB() ##Reset database contents
        self.ui.tableWidget.setRowCount(0) #Refresh tableWidget operation
    def inquiryDB(self):
        print('系統通知: log query button has been pressed')
        peoplename = self.ui.comboBox2.currentText()
        place = self.ui.comboBox.currentText()
        starttime = self.ui.dateTimeEdit1.dateTime()
        starttime = starttime.toString("yyyy-MM-dd hh:mm:ss") #String
        starttime = datetime.datetime.strptime(starttime,'%Y-%m-%d %H:%M:%S') #convert to datatime format
        endtime = self.ui.dateTimeEdit2.dateTime()
        endtime = endtime.toString("yyyy-MM-dd hh:mm:ss") #String
        endtime = datetime.datetime.strptime(endtime,'%Y-%m-%d %H:%M:%S') #convert to datatime format

        if peoplename == 'Everyone':
            if place == 'Everywhere':
                sql = "select * from log where time between '%s' and '%s'" % (starttime, endtime)
            else:
                sql = "select * from log where place = '%s' and time between '%s' and '%s'" % (place, starttime, endtime)
        else:
            if place == 'Everywhere':
                sql = "select * from log where name = '%s' and time between '%s' and '%s'" % (peoplename, starttime, endtime)
            else:
                sql = "select * from log where name = '%s' and place = '%s' and time between '%s' and '%s'" % (peoplename, place, starttime, endtime)

        self.sqlofLog.cursor.execute(sql)
        results = self.sqlofLog.cursor.fetchall()
        
        self.ui.tableWidget.setRowCount(0) #Refresh tableWidget operation
        x = 0
        for i in results:
            y = 0
            row_count = self.ui.tableWidget.rowCount()  #return current row
            self.ui.tableWidget.insertRow(row_count)  #insert last row data
            for ii in i:
                self.ui.tableWidget.setItem(x, y, QTableWidgetItem(str(results[x][y])))
                y += 1
            x += 1
    ###log功能實現###

class ReserveWindow():
    def __init__(self):
        self.ui = QUiLoader().load('Reserve.ui')
        self.ui.setFixedSize(self.ui.width(), self.ui.height())
        self.ui.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.ui.pushButton.clicked.connect(self.inquiryReserveDB)
        self.ui.pushButton2.clicked.connect(self.clearReserveDB)

        #當下時間
        nowdatetime = str(datetime.datetime.now()).split('.')[0]
        nowdatetime = datetime.datetime.strptime(nowdatetime, '%Y-%m-%d %H:%M:%S')
        print('Datetime: ',nowdatetime,'Type: ',type(nowdatetime))
        #顯示當下時間
        self.ui.dateTimeEdit1.setDateTime(nowdatetime)
        self.ui.dateTimeEdit2.setDateTime(nowdatetime)

        #MySQL funcitons
        self.sqlofLog = sqls.Fun()

        #從資料庫獲取所有住戶姓名
        allname = self.sqlofLog.getAllname()  
        #加入到qt姓名框
        for i in allname:
            self.ui.comboBox2.addItem(i[0])
        #從資料庫獲取所有地點
        allplace = self.sqlofLog.getAllplace() 
        #加入到qt地點框
        for i in allplace:
            self.ui.comboBox.addItem(i[0])

        results = self.sqlofLog.tableWidgetDisplay2() #最近50筆資料
        x = 0
        for i in results:
            y = 0
            row_count = self.ui.tableWidget.rowCount()  #return current row
            self.ui.tableWidget.insertRow(row_count)  #insert last row data
            for ii in i:
                self.ui.tableWidget.setItem(x, y, QTableWidgetItem(str(results[x][y])))
                y += 1
            x += 1    

    ###reserve功能實現###
    def clearReserveDB(self):
        self.sqlofLog.resetReserveDB() ##Reset database contents
        self.ui.tableWidget.setRowCount(0) #Refresh tableWidget operation
    def inquiryReserveDB(self):
        print('系統通知: Reserve query button has been pressed')
        peoplename = self.ui.comboBox2.currentText()
        place = self.ui.comboBox.currentText()
        starttime = self.ui.dateTimeEdit1.dateTime()
        starttime = starttime.toString("yyyy-MM-dd hh:mm:ss") #String
        starttime = datetime.datetime.strptime(starttime,'%Y-%m-%d %H:%M:%S') #convert to datatime format
        endtime = self.ui.dateTimeEdit2.dateTime()
        endtime = endtime.toString("yyyy-MM-dd hh:mm:ss") #String
        endtime = datetime.datetime.strptime(endtime,'%Y-%m-%d %H:%M:%S') #convert to datatime format

        if peoplename == 'Everyone':
            if place == 'Everywhere':
                sql = "select * from reserve where start between '%s' and '%s'" % (starttime, endtime)
            else:
                sql = "select * from reserve where place = '%s' and and start between '%s' and '%s'" % (place, starttime, endtime)
        else:
            if place == 'Everywhere':
                sql = "select * from reserve where name = '%s' and start between '%s' and '%s'" % (peoplename, starttime, endtime)
            else:
                sql = "select * from reserve where name = '%s' and place = '%s' and start between '%s' and '%s'" % (peoplename, place, starttime, endtime)

        self.sqlofLog.cursor.execute(sql)
        results = self.sqlofLog.cursor.fetchall()
        
        self.ui.tableWidget.setRowCount(0) #Refresh tableWidget operation
        x = 0
        for i in results:
            y = 0
            row_count = self.ui.tableWidget.rowCount()  #return current row
            self.ui.tableWidget.insertRow(row_count)  #insert last row data
            for ii in i:
                self.ui.tableWidget.setItem(x, y, QTableWidgetItem(str(results[x][y])))
                y += 1
            x += 1
    ###reserve功能實現###

class UserListWindow():
    def __init__(self):
        self.ui = QUiLoader().load('UserList.ui')
        self.ui.setFixedSize(self.ui.width(), self.ui.height())
        #self.ui.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.ui.label.setText("Total User: %d" % totalUser)

        x = 0
        for i in userdic:
            row_count = self.ui.tableWidget.rowCount()  #return current row
            self.ui.tableWidget.insertRow(row_count)  #insert last row data
            self.ui.tableWidget.setItem(x, 0, QTableWidgetItem(str(userdic[i]))) #住戶姓名
            #self.ui.tableWidget.setItem(x, 0, QTableWidgetItem(QIcon('./icon/close.png', ''))) #方案一 包含文字內容

            picture = QLabel("")
            picture.setPixmap(QPixmap('data/' + userdic[i] + '/' + '1.jpg').scaled(256, 128)) #縮小
            #picture.setPixmap(QPixmap('./data/User1/1.jpg').scaled(64, 32)) #測試用
            self.ui.tableWidget.setCellWidget(x, 1, picture)
            x += 1
        #resized 避免圖片過小
        self.ui.tableWidget.resizeRowsToContents()
        self.ui.tableWidget.resizeColumnsToContents() 

#-----人臉識別-----#

class Camera:

    def __init__(self, camnum, QTLabel):
        self.nameAndLocation = 'PC_Webcam' #用於紀錄Webcam_name
        self.displayMode = 0 #用於紀錄Webcam_name display mode
        self.camnum = camnum
        self.QTLabel = QTLabel
        self.cap = cv2.VideoCapture(self.camnum)
        #日後可替換其他模型、權重(https://github.com/mitre/biqt-face/tree/master/config/haarcascades) *需連先前Code一同修改*
        self.detector = cv2.CascadeClassifier('haarcascades/haarcascade_frontalface_alt2.xml') 
        self.model = cv2.face.LBPHFaceRecognizer_create()

    def display(self):
        sqlofDisplay = sqls.Fun()
        facecountDic = {} #記錄人臉重複的次數
        faceMaxNum = 5 # 人臉重複的次數上限
        WarncountDic = 0 #記錄未知人臉重複的次數
        WarnMaxNum = 15 # 未知人臉重複的次數上限
        faceList = [] # Save current frame face data
        tempfaceList = [] # face list licluded name
        

        if os.path.exists('model/model.yml'):  #如果model資料夾下存在人臉訓練模型
            yml = 'model' + '/' + 'model.yml'
            self.model.read(yml)   #讀取已訓練模型
                    
        while self.cap.isOpened():  #如果開啟攝影機成功
            while True:
                ret, img = self.cap.read()  #讀取影像
                if ret:
                    frameResize = cv2.resize(img, (1440, 810)) #重製大小
                    img = cv2.cvtColor(frameResize, cv2.COLOR_BGR2GRAY) #gray用於predict
                    self.faces = self.detector.detectMultiScale(img, 1.1, 3)
                    #scaleFactor=1.1 此參數設定的越大，計算速度越快，但可能會錯過了某個大小的人臉
                    #minNeighbors=3 由於可能會檢測出很多個人臉，透過minNeighbors參數
                    #只有其「Neighbors」大於等於這個值的結果才認為是正確結果。(此處設3)
                    frameResize = cv2.putText(frameResize, self.nameAndLocation, (7, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    #用於顯示視訊裝置名字 可以註解掉
                    for (x, y, w, h) in self.faces:
                        cv2.rectangle(frameResize, (x, y), (x + w, y + h), (0, 0, 255), 2) #框選人臉R

                        if os.path.exists('model/model.yml'):  #如果model資料夾下存在已訓練模型
                            id, val = self.model.predict(img[y:y + h, x:x + w])
                            print('匹配值:', "{:6.2f}".format(val))
                            if val < 70:
                                cv2.putText(frameResize, userdic[id], (x + 5, y + 15), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                                #計算人臉重複次數
                                faceList.append(userdic[id])
                                if userdic[id] not in tempfaceList:
                                    facecountDic[userdic[id]] = 1
                                    WarncountDic = 0
                                else:
                                    facecountDic[userdic[id]] += 1
                                    WarncountDic = 0
                            #警報系統
                            else:
                                cv2.putText(frameResize, 'person', (x + 5, y + 15), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                                WarncountDic+=1
                                if WarncountDic > WarnMaxNum: #人臉不匹配次數達系統限制次數時
                                    winsound.PlaySound('alert', winsound.SND_ASYNC) #撥放音效
                                    self.mui = QUiLoader().load('Main.ui')
                                    QMessageBox.about(self.mui, 'Warning', '系統檢測到未知人員在%s出沒!' % self.nameAndLocation) #警告視窗
                                    print("系統通知: 檢測到未知人員出沒!")
                                    nowdatetime = str(datetime.datetime.now()).split('.')[0]
                                    nowdatetime = datetime.datetime.strptime(nowdatetime, '%Y-%m-%d %H:%M:%S')
                                    state = 'Warning'
                                    sqlofDisplay.saveNameTimePic("Unknown", self.nameAndLocation, state, nowdatetime)
                                    WarncountDic = 0 #重置人臉警報進度

                                    if not os.path.exists('data' + '/' + 'Unknown'): #如果data資料夾下不存在"Unknown"資料夾
                                        os.mkdir('data' + '/' + 'Unknown') #創建"Unknown"資料夾
                                    #資料夾名不能含有:字元 故轉換成-
                                    cv2.imwrite('data' + '/' + 'Unknown' + '/' + str(nowdatetime).replace(':', '-') + '.jpg', img)
                                    #於data/Unknown資料夾下儲存圖片 檔名為拍攝當下時間 用於管理員查看
                                    continue


                    frameResize = cv2.cvtColor(frameResize,cv2.COLOR_BGR2RGB)
                    img = QImage(frameResize.data, frameResize.shape[1], frameResize.shape[0], frameResize.shape[1]*3, QImage.Format_RGB888)
                    
                    self.QTLabel.setPixmap(QPixmap.fromImage(img))

                    #計算人臉重複的次數
                    for name,count in facecountDic.items():
                        if count >= faceMaxNum:
                            # 如果超過人臉重複的次數上限
                            nowdatetime = str(datetime.datetime.now()).split('.')[0]
                            nowdatetime = datetime.datetime.strptime(nowdatetime, '%Y-%m-%d %H:%M:%S')

                            #預約對比系統
                            reserve = sqlofDisplay.comparison()
                            state = 'Closed'
                            for row in reserve:
                                #判斷姓名，位置，時間是否對應
                                if row[0] == name and row[1] == self.nameAndLocation and (nowdatetime > row[2] and nowdatetime < row[3]):
                                    state = 'Open'
                                    break

                            sqlofDisplay.saveNameTimePic(name, self.nameAndLocation, state, nowdatetime)
                            facecountDic[name] = 0 # set to 0
                    tempfaceList = faceList #Save current frame
                    faceList = [] #Reset current frame to get new face data
                
                    cv2.waitKey(10)
                else:
                    self.cap.release()
                    self.QTLabel.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片
                    print('released!')
                    break

    #Face training mode 只檢測但不識別
    def WebcamTrainingMode(self):
        while self.cap.isOpened():
            while True:
                ret, frame = self.cap.read()
                if ret:
                    frameResize = cv2.resize(frame, (960, 540))
                    frame = cv2.cvtColor(frameResize, cv2.COLOR_BGR2GRAY)
                    faces = self.detector.detectMultiScale(frame, 1.3, 5)
                    frameResize = cv2.putText(frameResize, 'Face training mode', (7, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

                    for (x, y, w, h) in faces:
                        cv2.rectangle(frameResize, (x, y), (x + w, y + h), (0, 0, 255), 2)

                    frameResize = cv2.cvtColor(frameResize, cv2.COLOR_BGR2RGB)
                    img = QImage(frameResize.data, frameResize.shape[1],
                                 frameResize.shape[0], frameResize.shape[1]*3, QImage.Format_RGB888)

                    self.QTLabel.setPixmap(QPixmap.fromImage(img))
                    cv2.waitKey(10)
                else:
                    self.cap.release()
                    self.QTLabel.setPixmap(QPixmap('./icon/close.png')) #讀取icon資料夾下黑畫面圖片
                    print('released!')
                    break

    def close(self):
        global key
        if self.camnum == 0:
            key = 0
        self.cap.release()

app = QApplication([])
mainwindow = MWindow()
mainwindow.mui.show()
app.exec_()