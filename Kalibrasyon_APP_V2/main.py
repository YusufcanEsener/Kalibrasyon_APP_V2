
#------------KÜTPHANEMİZ--------
import sys
from PyQt5 import QtWidgets
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QIntValidator
from sertplas import *
from sertplas import Ui_MainWindow
from PyQt5.QtWidgets import QMessageBox
# from PIL.ImageQt import Image
from sshConn import *
import hmac
from hashlib import sha256
import modbus




main_secret = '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'
main_user = 'admin'

#------------UYGULAMA------------
Uygulama = QApplication(sys.argv)
pencere = QMainWindow()
ui=Ui_MainWindow()
ui.setupUi(pencere)
pencere.showMaximized()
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

active_ssh_worker = None


class SSHWorker(QThread):
    finished_signal = pyqtSignal(bool, object)

    def __init__(self, task_fn):
        super().__init__()
        self.task_fn = task_fn

    def run(self):
        try:
            result = self.task_fn()
            self.finished_signal.emit(True, result)
        except Exception as err:
            self.finished_signal.emit(False, err)


ssh_session_id = 0


def start_ssh_task(task_fn, on_success, on_error, status_msg="Cihaza bağlanılıyor..."):
    global active_ssh_worker, ssh_session_id
    if active_ssh_worker is not None and active_ssh_worker.isRunning():
        ui.log_event("WARNING", "Devam eden bir SSH işlemi var, lütfen bekleyin...")
        return

    ssh_session_id += 1
    current_session = ssh_session_id

    if status_msg:
        ui.log_event("INFO", status_msg)
    ui.updateStatus("ssh", "connecting", "SSH: Bağlanıyor...")
    ui.updateStatus("process", "working", "Durum: İşlem Sürüyor")

    worker = SSHWorker(task_fn)
    active_ssh_worker = worker

    def _on_done(ok, payload):
        global active_ssh_worker
        if current_session != ssh_session_id:
            return
        active_ssh_worker = None
        if ok:
            ui.updateStatus("ssh", "disconnected", "SSH: Bağlantı Kesildi")
            ui.updateStatus("process", "op_success", "Durum: SSH İşlem Başarılı")
            on_success(payload)
        else:
            ui.updateStatus("ssh", "error", "SSH: Hata")
            ui.updateStatus("process", "error", "Durum: SSH Hatası")
            on_error(payload)

    worker.finished_signal.connect(_on_done)
    worker.finished.connect(worker.deleteLater)
    worker.start()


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
    item = ui.listView.currentItem()
    if item is None:
        return
    ip = item.text().split()
    if not ip:
        return
    target_ip = str(ip[0])
    ui.updateStatus("device", "selected", f"Cihaz: Seçildi ({target_ip})")

    def _task():
        connection = ssh(target_ip, SSH_NAME, SSH_PASS)
        conn = connection.execCommand('ifconfig')

        mac_raw = str(conn[3][13:31]).replace(" ", "")
        mac1 = mac_raw.replace(":", "")
        mac_and_main = mac1 + main_secret
        main_and_mac = main_secret + mac1

        magic_secret = hmac.new(bytes(main_and_mac, 'latin-1'), msg=bytes(mac_and_main, 'latin-1'), digestmod=sha256).hexdigest()
        main_password = hmac.new(bytes(magic_secret, 'latin-1'), msg=bytes(main_user, 'latin-1'), digestmod=sha256).hexdigest()

        isValid, data = file.fileOP_read(UPDATEDFILE)
        if not isValid:
            raise Exception("Dosya kaydı başarısız.")

        data["ip"] = str(conn[1][13:27]).replace(" ", "")
        data["mac"] = mac_raw
        data["password"] = str(main_password)
        file.fileOP_write(UPDATEDFILE, data)

        perm_conn = ssh(data["ip"], SSH_NAME, SSH_PASS)
        perm_conn.setPermission()
        return {"ip": data["ip"], "mac": mac_raw, "password": str(main_password)}

    def _on_success(res):
        ui.lnip.setText(res["ip"])
        ui.lnmac.setText(res["mac"])
        ui.lnpass.setText(res["password"])
        ui.set_status_badge(ui.lblStatusDevice, "connected", f"Cihaz: {res['ip']}")
        ui.set_step_state(0, "done")
        ui.set_step_state(1, "done")
        ui.set_step_state(2, "done")
        ui.log_event("SUCCESS", f"Cihaz bilgileri alındı ve izin verildi ({res['ip']}).")
        ui.btnGetFile.setEnabled(True)
        ui.listView.clear()

    def _on_error(err):
        ui.set_step_state(1, "error")
        ui.log_event("ERROR", "Bağlantı hatası: " + str(err))
        showCustomErrorDialog("Test cihazı internete bağlı değil veya SSH yanıt vermiyor. Lütfen bağlantıyı kontrol ediniz.")

    start_ssh_task(_task, _on_success, _on_error, f"{target_ip} adresine bağlanılıyor...")
    
def clearLog():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Hata kayıtları silinemedi")
        return

    def _task():
        faultLog = ssh(data["ip"], SSH_NAME, SSH_PASS)
        faultLog.logClear()

    def _on_success(_):
        ui.log_event("Bilgi", "Hata kayıtları başarılı bir şekilde silindi.")
        ui.btnOpenCom.setEnabled(True)
        ui.btnClear.setEnabled(False)

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Hata kayıtları siliniyor...")

def getFile():
    currClibFile = file.getExtension(TOFILECLBRT)
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Dosyalar Alınamadı")
        return

    def _task():
        connection = ssh(data["ip"], SSH_NAME, SSH_PASS)
        connection.getFile(FROMFILECLBRT, currClibFile)
        mac = data["mac"][::-1]
        cp_id = "Volti-SS3-" + mac.replace(':', '')
        data["chargePointId"] = cp_id
        file.fileOP_write(UPDATEDFILE, data)
        return cp_id

    def _on_success(cp_id):
        ui.lnchargeid.setText(cp_id)
        ui.set_step_state(4, "done")
        ui.log_event("SUCCESS", f"meterCalibration.json alındı ({cp_id}).")
        ui.btnGetFile.setEnabled(False)
        ui.btnAuthPerm.setEnabled(True)

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Dosyalar alınıyor...")
            
def reset():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Resetleme gerçekleşmedi.")
        return

    def _task():
        res = ssh(data["ip"], SSH_NAME, SSH_PASS)
        res.reset()

    def _on_success(_):
        ui.log_event("Bilgi", "Cihaz başarılı bir şekilde resetlendi.")
        ui.btnReset.setEnabled(False)
        ui.btnCall.setEnabled(True)
        if ui.lnsernmr.text() != "":
            ui.btnkaydet.setEnabled(True)

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Cihaz resetleniyor...")
    
def refresh():
    ui.updateStatus("device", "scanning", "Cihaz: Taranıyor...")
    ui.listView.clear()
    cmd_out = os.popen("arp -a").read()
    line_arr = cmd_out.split('\n')
    line_count = len(line_arr)

    y = []
    for i in range(0, line_count):
        y.append(line_arr[i])
    
    ui.listView.addItems(y)
    if any(line.strip() for line in y):
        ui.updateStatus("device", "found", "Cihaz: Cihaz Bulundu")
        ui.log_event("Bilgi", "Ağ taraması tamamlandı.")
    else:
        ui.updateStatus("device", "unreachable", "Cihaz: Erişilemiyor")
        ui.log_event("Uyarı", "Ağ taramasında cihaz bulunamadı.")
    
    if not file.doesFileExists(UPDATEDFILE):
        aList = {"ip":"", "mac":"", "password":"", "chargePointId":"", "tagID":"", "voltage1": 0, "voltage2": 0, "voltage3": 0, "current1": 0, "current2": 0, "current3": 0, "testCount":0, "testsOutput1": "", "testsOutput2": "", "testsOutput3": "", "testsOutput4": "", "testsOutput5": ""}
        jsonString = json.dumps(aList)
        ex = file.getExtension("\\"+UPDATEDFILE)
        file.createFile(ex, jsonString)
        ui.log_event("Bilgi", "Dosya oluşturuldu")


def g_Auth():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Otorizasyon Başarısız.")
        return

    def _task():
        auth = ssh(data["ip"], SSH_NAME, SSH_PASS)
        auth.authorization()

    def _on_success(_):
        ui.log_event("Bilgi", "Otorizasyon Başarılı.")
        ui.btnAuth.setEnabled(False)
        ui.btnCalib.setEnabled(True)

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Otorizasyon yapılıyor...")
        
def auth_Perm():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Otorizasyon İzni verilemedi.")
        return

    def _task():
        setUART = ssh(data["ip"], SSH_NAME, SSH_PASS)
        setUART.setPermissionUart()

    def _on_success(_):
        ui.log_event("Bilgi", "Otorizasyon İzni verildi.")
        ui.btnAuth.setEnabled(True)
        ui.btnAuthPerm.setEnabled(False)

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Otorizasyon izni veriliyor...")
        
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
            ui.set_status_badge(ui.lblStatusDB, "connecting", "DB: Bağlanıyor...")
            isOK, count = db.SELECT(values)
            if not isOK:
                ui.set_status_badge(ui.lblStatusDB, "error", "DB: Hata")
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
                count = count + 1
                data["testCount"] = count
                ui.updateStatus("modbus", "connecting", "Modbus: Bağlanıyor...")
                mb_ok = False
                try:
                    modbus_values = modbus.MBus.connect(ui.cmbCom.currentText())
                    mb_ok = True
                    ui.updateStatus("process", "op_success", "Durum: Modbus Okuma Başarılı")
                except Exception as mb_err:
                    ui.updateStatus("modbus", "error", "Modbus: Hata")
                    ui.updateStatus("process", "error", "Durum: Modbus Hatası")
                    ui.log_event("Hata", "Modbus okuma hatası: " + str(mb_err))
                    return
                finally:
                    if mb_ok:
                        ui.updateStatus("modbus", "disconnected", "Modbus: Bağlantı Kesildi")
                data[f"testsOutput{count}"] = ",".join(map(str, modbus_values))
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
                        ui.updateStatus("db", "disconnected", "DB: Bağlantı Kesildi")
                        ui.updateStatus("process", "op_success", "Durum: Kayıt Başarılı")
                        ui.set_step_state(7, "done", "Kaydedildi")
                        ui.log_event("Başarı", msg)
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
                        ui.set_status_badge(ui.lblStatusDB, "error", "DB: Hata")
                        ui.log_event("Hata", msg)
            else:
                ui.log_event("Bilgi", "Bu cihaza kayıt yapılamaz!!!")
        else:
            ui.log_event("Bilgi", "Barkod numarası girilmedi.")
      except Exception as err:
          ui.set_status_badge(ui.lblStatusDB, "error", "DB: Hata")
          ui.set_status_badge(ui.lblStatusModbus, "error", "Modbus: Hata")
          ui.log_event("Hata", "Kayıt sırasında hata oluştu: " + str(err))
        
            
def showNewWindow(self):
    ui.openWindow()
    ui.btnCalib.setEnabled(False)
    ui.btnReset.setEnabled(True)

def testAuth():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Otorizasyon İzni verilemedi.")
        return

    def _task():
        setUART = ssh(data["ip"], SSH_NAME, SSH_PASS)
        setUART.setPermissionUart()
        auth = ssh(data["ip"], SSH_NAME, SSH_PASS)
        auth.authorization()

    def _on_success(_):
        ui.log_event("Bilgi", "Otorizasyon İzni ve Otorizasyon verildi.")

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Test otorizasyonu yapılıyor...")

def testRst():
    isValid, data = file.fileOP_read(UPDATEDFILE)
    if not isValid:
        ui.log_event("Bilgi", "Otorizasyon İzni verilemedi.")
        return

    def _task():
        logClr = ssh(data["ip"], SSH_NAME, SSH_PASS)
        logClr.logClear()
        rst = ssh(data["ip"], SSH_NAME, SSH_PASS)
        rst.reset()

    def _on_success(_):
        ui.log_event("Bilgi", "Hatalar silindi ve Cihaz Resetlendi.")

    def _on_error(err):
        ui.log_event("Bilgi", "Bağlantıda bir hata oluştu. Hata: " + str(err))

    start_ssh_task(_task, _on_success, _on_error, "Hatalar siliniyor ve cihaz resetleniyor...")

def fullAutoInfo():
    ui.log_event("Bilgi", "Full otomasyon henüz etkin değil. Lütfen manuel işlem butonlarını kullanın.")
    QMessageBox.information(pencere, "Bilgi", "Full otomasyon henüz etkin değildir.\nLütfen manuel işlem butonlarını kullanınız.")

#------BUTON KISMI---------
ui.btnFullAuto.clicked.connect(fullAutoInfo)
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
