import pymysql

class Fun:
    def __init__(self):
        self.db = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='face'
        )
        self.cursor = self.db.cursor()

    def saveNameTimePic(self, xcname, xcplace, xstate, xctime):
        sql = "insert into log(name,place,state,time) values ('%s', '%s', '%s', '%s')" % (xcname, xcplace, xstate, xctime)
        try:
            self.cursor.execute(sql)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            print('保存住戶姓名、地點、時間失敗')
            print(e.args)
            print(str(e))
            print(repr(e))

    def resetDB(self):
        print('Reset database and initialize tables')
        sql = "TRUNCATE TABLE log"
        self.cursor.execute(sql)
        try:
            self.db.commit()
        except:
            self.db.rollback()

    #預約比對日誌功能
    def comparison(self):
        sql = "select * from reserve"
        self.cursor.execute(sql)
        #fetchall()獲取查詢結果的所有資料
        results = self.cursor.fetchall()
        return results

    def resetReserveDB(self):
        print('Reset database and initialize tables')
        sql = "TRUNCATE TABLE reserve"
        self.cursor.execute(sql)
        try:
            self.db.commit()
        except:
            self.db.rollback()

    def tableWidgetDisplay(self):
        sql = "select * from log order by time desc limit 100"
        #limit顯示最近log
        self.cursor.execute(sql)
        #fetchall()獲取查詢結果的所有資料
        results = self.cursor.fetchall()
        return results
    
    def tableWidgetDisplay2(self):
        sql = "select * from reserve order by end desc limit 100"
        #limit顯示最近log
        self.cursor.execute(sql)
        #fetchall()獲取查詢結果的所有資料
        results = self.cursor.fetchall()
        return results

    def delFace(self, name):
        sql = "delete from login where username = '%s'" % name
        self.cursor.execute(sql)
        try:
            self.db.commit()
            print('帳號刪除成功')
        except:
            self.db.rollback()
            print('刪除帳號失敗')

    def resetFaceDB(self):
        print('Reset and initialize login table')
        sql = "TRUNCATE TABLE login" #刪除所有資料
        sql1 = "insert into login(username, password) values ('admin', 'admin')" #保留管理員帳號
        self.cursor.execute(sql)
        self.cursor.execute(sql1)
        try:
            self.db.commit()
        except:
            self.db.rollback()

    def getAllname(self):
        sql = "select distinct name from log"
        self.cursor.execute(sql)
        results = self.cursor.fetchall()
        return results

    def getAllplace(self):
        sql = "select distinct place from log"
        self.cursor.execute(sql)
        results = self.cursor.fetchall()
        return results
    
    def register(self, registerUsername, registerPassword):
        sql = "insert into login(username, password) values ('%s', '%s')" % (registerUsername, registerPassword)
        try:
            self.cursor.execute(sql)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            print('Registration failed.')
            print(e.args)
            print(str(e))
            print(repr(e))

    def getAllusername(self):
        sql = "select distinct username from login"
        self.cursor.execute(sql)
        results = self.cursor.fetchall()
        return results

    def dbclose(self):
        self.db.close()