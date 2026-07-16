
#------------KÜTPHANEMİZ--------
import sys
from time import time
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QIntValidator
from sertplas import *
from sertplas import Ui_MainWindow
from PyQt5.QtWidgets import QMessageBox
# from PIL.ImageQt import Image
from sshConn import *
import hmac
import qrcode
from hashlib import sha256
import modbus




main_secret = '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'
main_user = 'admin'

#------------UYGULAMA------------
Uygulama = QApplication(sys.argv)
pencere = QMainWindow()
ui=Ui_MainWindow()
ui.setupUi(pencere)
pencere.show()
file = FILE_Operation()


ui.btnCalib.setEnabled(False)
ui.btnCall.setEnabled(False)
ui.btnClear.setEnabled(False)
ui.btnGetFile.setEnabled(True)
ui.btnkaydet.setEnabled(False)
ui.btnReset.setEnabled(False)
ui.btnAuth.setEnabled(False)
ui.btnAuthPerm.setEnabled(False)
ui.btnOpenCom.setEnabled(False)

def restart_app():
    QProcess.startDetached(sys.executable, sys.argv)
    QCoreApplication.quit()

def showCustomErrorDialog(error_message):
    msgBox = QMessageBox()
    msgBox.setIcon(QMessageBox.Critical)
    msgBox.setWindowTitle("Bağlantı Hatası")  # Pencere başlığı
    msgBox.setText("Bağlantı kurulamadı!")     # Kalın ana mesaj
    msgBox.setInformativeText(error_message)   # Alt açıklama metni

    # Butonları özelleştiriyoruz
    retry_button = QPushButton("Tekrar Dene")
    close_button = QPushButton("Kapat")

    msgBox.addButton(retry_button, QMessageBox.AcceptRole)
    msgBox.addButton(close_button, QMessageBox.RejectRole)

    # Kullanıcının seçimini al
    ret = msgBox.exec_()

    if msgBox.clickedButton() == retry_button:
        restart_app()  

def clickedListbox():
    try:
        item = ui.listView.currentItem()
        ip = item.text().split()

        cmd = 'ifconfig'
        try:
            connection = ssh(str(ip[0]), SSH_NAME, SSH_PASS)
            conn = connection.execCommand(cmd)
        except paramiko.ssh_exception.NoValidConnectionsError as err:
            raise Exception("SSH bağlantı hatası: " + str(err))

        ui.lnmac.setText(str(conn[3][13:31]).replace(" ", ""))
        mac1 = str(ui.lnmac.text().replace(":",""))
        mac_and_main = mac1 + main_secret
        main_and_mac = main_secret + mac1

        magic_secret = hmac.new(bytes(main_and_mac , 'latin-1'), msg = bytes(mac_and_main , 'latin-1'), digestmod = sha256).hexdigest()
        main_password = hmac.new(bytes(magic_secret , 'latin-1'), msg = bytes(main_user , 'latin-1'), digestmod = sha256).hexdigest()
        ui.lnpass.setText(str(main_password))

        isValid, data = file.fileOP_read(UPDATEDFILE)
        if isValid:
            data["ip"] = str(conn[1][13:27]).replace(" ", "")
            data["mac"] = str(conn[3][13:31]).replace(" ", "")
            data["password"] = str(main_password)
            file.fileOP_write(UPDATEDFILE, data)

            connection = ssh(data["ip"], SSH_NAME, SSH_PASS)
            connection.setPermission()

            ui.msgList.clear()
            ui.msgList.addItem("Kayıt ve İzin başarılı")
            ui.btnGetFile.setEnabled(True)
            ui.listView.clear()
        else:
            raise Exception("Dosya kaydı başarısız.")

    except Exception as e:
       showCustomErrorDialog("Test cihazı internete bağlı değil. Lütfen test cihazının internet bağlantısını kontrol ediniz")
    
def clearLog():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            faultLog = ssh(data["ip"], SSH_NAME, SSH_PASS)
            faultLog.logClear()
            ui.msgList.clear()
            ui.msgList.addItem("Hata kayıtları başarılı bir şekilde silindi.")
            ui.btnOpenCom.setEnabled(True)
            ui.btnClear.setEnabled(False)
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Hata kayıtları silinemedi")
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
    except TimeoutError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))

def getFile():
    currClibFile = file.getExtension(TOFILECLBRT)
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            try:
                connection = ssh(data["ip"], SSH_NAME, SSH_PASS)
                connection.getFile(FROMFILECLBRT, currClibFile)
                mac = data["mac"][::-1]
                data["chargePointId"] = "Volti-SS3-" + mac.replace(':','')
                file.fileOP_write(UPDATEDFILE, data)
                ui.msgList.clear()
                ui.msgList.addItem("Dosyalar başarılı bir şekilde alındı")
                ui.btnGetFile.setEnabled(False)
                ui.btnAuthPerm.setEnabled(True)
            except:
                getFile()
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Dosyalar Alınamadı")
            
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
            
def reset():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            res = ssh(data["ip"], SSH_NAME, SSH_PASS)
            res.reset()
            ui.msgList.clear()
            ui.msgList.addItem("Cihaz başarılı bir şekilde resetlendi.")
            ui.btnReset.setEnabled(False)
            ui.btnCall.setEnabled(True)
            if ui.lnsernmr.text() != "":
                ui.btnkaydet.setEnabled(True)
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Resetleme gerçekleşmedi.")
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
    
def refresh():
    ui.listView.clear()
    cmd_out = os.popen("arp -a").read()
    line_arr = cmd_out.split('\n')
    line_count = len(line_arr)

    y = []
    for i in range(0, line_count):
        y.append(line_arr[i])
    
    z = (str(y[3]).split(' '))
    ui.listView.addItems(y)
    
    if not file.doesFileExists(UPDATEDFILE):
        aList = {f"ip":"", "mac":"", "password":"", "chargePointId":"", "tagID":"", "voltage1": {UPDATEDFILE["voltage1"]}, "voltage2": {UPDATEDFILE["voltage2"]}, "voltage3": {UPDATEDFILE["voltage3"]}, "current1": {UPDATEDFILE["current1"]}, "current2": {UPDATEDFILE["current2"]}, "current3": {UPDATEDFILE["current3"]}, "testCount":0, "testsOutput1": "", "testsOutput2": "", "testsOutput3": "", "testsOutput4": "", "testsOutput5": ""}
        jsonString = json.dumps(aList)
        ex = file.getExtension("\\"+UPDATEDFILE)
        file.createFile(ex, jsonString)
        ui.msgList.clear()
        ui.msgList.addItem("Dosya oluşturuldu")


def g_Auth():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            try:
                auth = ssh(data["ip"], SSH_NAME, SSH_PASS)
                auth.authorization()
                ui.msgList.clear()
                ui.msgList.addItem("Otorizasyon Başarılı.")
                ui.btnAuth.setEnabled(False)
                ui.btnCalib.setEnabled(True)
            except:
                g_Auth()
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Otorizasyon Başarısız.")
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
        
def auth_Perm():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            try:
                setUART = ssh(data["ip"], SSH_NAME, SSH_PASS)
                setUART.setPermissionUart()
                ui.msgList.clear()
                ui.msgList.addItem("Otorizasyon İzni verildi.")
                ui.btnAuth.setEnabled(True)
                ui.btnAuthPerm.setEnabled(False)
            except:
                auth_Perm()
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Otorizasyon İzni verilemedi.")
            
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
        
#-----------KAYDET------------
def KAYDET():
    import database
    isValid, data = file.fileOP_read(UPDATEDFILE)
    values = [data["ip"], data["mac"], data["password"], data["chargePointId"], str(data["voltage1"]),
              str(data["voltage2"]), str(data["voltage3"]), str(data["current1"]),
              str(data["current2"]), str(data["current3"]), data["tagID"], str(data["testCount"]), str(data["testsOutput1"]),
              str(data["testsOutput2"]), str(data["testsOutput3"]), str(data["testsOutput4"]), str(data["testsOutput5"])]
    db = database.db_Process()
    if isValid:
      try:
        if ui.lnsernmr.text() != None:
            isOK, count = db.SELECT(values)
            data_list=db.selecet_test_data(count,values)
            values = [data["ip"], data["mac"], data["password"], data["chargePointId"], str(data["voltage1"]),
            str(data["voltage2"]), str(data["voltage3"]), str(data["current1"]),
            str(data["current2"]), str(data["current3"]), data["tagID"], data["testCount"], str(data_list[0]), str(data_list[1]),
            str(data_list[2]), str(data_list[3]), str(data_list[4])]
            print("Ayarlnmış test verileri:")
            print(values)
            print (data)
            print("sunucudan okunan test sayısı: ")
            print(count)
            if count < 5:
                match count:
                    case 0:
                        count = count + 1
                        data["testCount"] = count
                        modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                        data["testsOutput1"] = str(modbus_values[0]) + "," + str(modbus_values[1]) + "," +  str(modbus_values[2]) + "," + str(modbus_values[3]) + \
                        "," + str(modbus_values[4]) + "," + str(modbus_values[5]) + "," + str(modbus_values[6]) + "," + str(modbus_values[7])
                    case 1:
                        count = count + 1
                        data["testCount"] = count
                        modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                        data["testsOutput2"] = str(modbus_values[0]) + "," + str(modbus_values[1]) + "," +  str(modbus_values[2]) + "," + str(modbus_values[3]) + \
                        "," + str(modbus_values[4]) + "," + str(modbus_values[5]) + "," + str(modbus_values[6]) + "," + str(modbus_values[7])
                    case 2:
                        count = count + 1
                        data["testCount"] = count
                        modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                        data["testsOutput3"] = str(modbus_values[0]) + "," + str(modbus_values[1]) + "," +  str(modbus_values[2]) + "," + str(modbus_values[3]) + \
                        "," + str(modbus_values[4]) + "," + str(modbus_values[5]) + "," + str(modbus_values[6]) + "," + str(modbus_values[7])
                    case 3:
                        count = count + 1
                        data["testCount"] = count
                        modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                        data["testsOutput4"] = str(modbus_values[0]) + "," + str(modbus_values[1]) + "," +  str(modbus_values[2]) + "," + str(modbus_values[3]) + \
                        "," + str(modbus_values[4]) + "," + str(modbus_values[5]) + "," + str(modbus_values[6]) + "," + str(modbus_values[7])
                    case 4:
                        count = count + 1
                        data["testCount"] = count
                        modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                        data["testsOutput5"] = str(modbus_values[0]) + "," + str(modbus_values[1]) + "," +  str(modbus_values[2]) + "," + str(modbus_values[3]) + \
                        "," + str(modbus_values[4]) + "," + str(modbus_values[5]) + "," + str(modbus_values[6]) + "," + str(modbus_values[7])
            file.fileOP_write(UPDATEDFILE, data)
            isValid, data = file.fileOP_read(UPDATEDFILE)
            values = [data["ip"], data["mac"], data["password"], data["chargePointId"], str(data["voltage1"]),
            str(data["voltage2"]), str(data["voltage3"]), str(data["current1"]),
            str(data["current2"]), str(data["current3"]), data["tagID"], str(data["testCount"]), str(data["testsOutput1"]),
            str(data["testsOutput2"]), str(data["testsOutput3"]), str(data["testsOutput4"]), str(data["testsOutput5"])]
            print("jsob dosyasına kayıt olan en son veriler :")
            print(values)
            
            if count < 5:
                if isOK:
                    print("Kaydetmeden önceki son veriler : ",data)
                    isOK, msg = db.UPDATE(values)
                    
                    if isOK:
                        ui.msgList.clear()
                        ui.msgList.addItem(msg)
                        ui.lnsernmr.clear()
                        ui.btnCalib.setEnabled(False)
                        ui.btnCall.setEnabled(False)
                        ui.btnClear.setEnabled(False)
                        ui.btnGetFile.setEnabled(False)
                        ui.btnkaydet.setEnabled(False)
                        ui.btnReset.setEnabled(False)
                        ui.btnAuth.setEnabled(False)
                        ui.btnAuthPerm.setEnabled(False)
                        
                    else:
                        ui.msgList.clear()
                        ui.msgList.addItem(msg)
            else:
                ui.msgList.clear()
                ui.msgList.addItem("Bu cihaza kayıt yapılamaz!!!")
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Barkod numarası girilmedi.")
      except: 
          KAYDET()
        
            
def showNewWindow(self):
    ui.openWindow()
    ui.btnCalib.setEnabled(False)
    ui.btnReset.setEnabled(True)

def testAuth():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            setUART = ssh(data["ip"], SSH_NAME, SSH_PASS)
            setUART.setPermissionUart()
            auth = ssh(data["ip"], SSH_NAME, SSH_PASS)
            auth.authorization()
            ui.msgList.clear()
            ui.msgList.addItem("Otorizasyon İzni ve Otorizasyon verildi.")
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Otorizasyon İzni verilemedi.")
            
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))

def testRst():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    try:
        if isValid:
            logClr = ssh(data["ip"], SSH_NAME, SSH_PASS)
            logClr.logClear()
            rst = ssh(data["ip"], SSH_NAME, SSH_PASS)
            rst.reset()
            ui.msgList.clear()
            ui.msgList.addItem("Hatalar silindi ve Cihaz Resetlendi.")
        else:
            ui.msgList.clear()
            ui.msgList.addItem("Otorizasyon İzni verilemedi.")
            testRst()
            
    except paramiko.ssh_exception.NoValidConnectionsError as err:
        ui.msgList.clear()
        ui.msgList.addItem("Bağlantıda bir hata oluştu. Hata: " + str(err))
        testRst()

#------BUTON KISMI---------
ui.btnTestAuth.clicked.connect(testAuth)
ui.btnTestRst.clicked.connect(testRst)
ui.btnAuth.clicked.connect(g_Auth)
ui.btnGetFile.clicked.connect(getFile)
ui.btnClear.clicked.connect(clearLog)
ui.btnAuthPerm.clicked.connect(auth_Perm)
ui.btnReset.clicked.connect(reset)
ui.btnkaydet.clicked.connect(KAYDET)
ui.btnCall.clicked.connect(ui.takeinputs)
ui.btnCalib.clicked.connect(showNewWindow)
ui.listView.clicked.connect(clickedListbox)
ui.btnRefresh.clicked.connect(refresh)

sys.exit(Uygulama.exec_())
