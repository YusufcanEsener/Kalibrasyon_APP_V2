# -*- coding: utf-8 -*-

import os
from datetime import datetime
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QTimer, QSize
from PyQt5.QtSerialPort import QSerialPortInfo, QSerialPort
import minimalmodbus
from sshConn import *
from fileOP import *

file = FILE_Operation()
ICON_DIR = os.path.join(os.path.dirname(__file__), "assets", "icons")


def _load_icon(name):
    return QtGui.QIcon(os.path.join(ICON_DIR, name))

CALIB_STYLESHEET = """
QMainWindow, QWidget#centralwidget {
    background-color: #F3F4F6;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
    color: #111C33;
}
QFrame#TopHeader {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}
QFrame#Card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}
QLabel#CardTitle {
    font-size: 11pt;
    font-weight: 700;
    color: #111C33;
}
QPushButton {
    background-color: #1E56A0;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
    min-height: 34px;
}
QPushButton:hover {
    background-color: #003E80;
}
QPushButton:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
}
QPushButton#btnCalibrate {
    background-color: #15803D;
}
QPushButton#btnCalibrate:hover {
    background-color: #166534;
}
QPushButton#btnCalibrate:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
}
QPushButton#btnBackToMain {
    background-color: #F8FAFC;
    color: #111C33;
    border: 1px solid #CBD5E1;
}
QPushButton#btnBackToMain:hover {
    background-color: #E2E8F0;
}
QComboBox, QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 5px 8px;
    color: #111C33;
}
"""

CALIB_STEPS = [
    "1. Referans ölçümün okunması",
    "2. Cihaz ölçümlerinin okunması",
    "3. Gain değerlerinin hesaplanması",
    "4. Kalibrasyon dosyasının güncellenmesi",
    "5. Son ölçümlerin doğrulanması",
]


class Ui_Calibration(object):
    def log_event(self, level, message):
        ts = datetime.now().strftime("%H:%M:%S")
        item = QtWidgets.QListWidgetItem(f"[{ts}] [{level}] {message}")
        if level in ("ERROR", "Hata"):
            item.setForeground(QtGui.QColor("#BA1A1A"))
        elif level in ("SUCCESS", "Başarı"):
            item.setForeground(QtGui.QColor("#15803D"))
        elif level in ("WARNING", "Uyarı"):
            item.setForeground(QtGui.QColor("#B45309"))
        else:
            item.setForeground(QtGui.QColor("#111C33"))
        self.msgList.addItem(item)
        self.msgList.scrollToBottom()

    def set_calib_status(self, text, bg="#E2E8F0", fg="#475569"):
        self.lblCalibStatus.setText(text)
        self.lblCalibStatus.setStyleSheet(
            f"background-color: {bg}; color: {fg}; border-radius: 5px; padding: 4px 10px; font-weight: 600; font-size: 9pt;"
        )

    def set_calib_step(self, index, state):
        if not hasattr(self, "calib_step_labels") or index < 0 or index >= len(self.calib_step_labels):
            return
        lbl = self.calib_step_labels[index]
        name = CALIB_STEPS[index]
        if state == "done":
            lbl.setText(f"✓ {name}")
            lbl.setStyleSheet("background-color: #DCFCE7; color: #15803D; border-radius: 5px; padding: 5px 8px; font-weight: 600; font-size: 9pt;")
        elif state == "error":
            lbl.setText(f"✕ {name}")
            lbl.setStyleSheet("background-color: #FEE2E2; color: #BA1A1A; border-radius: 5px; padding: 5px 8px; font-weight: 600; font-size: 9pt;")
        else:
            lbl.setText(f"○ {name}")
            lbl.setStyleSheet("background-color: #F8FAFC; color: #475569; border: 1px solid #CBD5E1; border-radius: 5px; padding: 5px 8px; font-size: 9pt;")

    def _load_current_gains(self):
        isValid, cal_data = file.fileOP_read(TOFILECLBRT)
        if not isValid:
            return
        mapping = [
            (self.lblGain1_Cur, "u_gain_a"),
            (self.lblGain2_Cur, "u_gain_b"),
            (self.lblGain3_Cur, "u_gain_c"),
            (self.lblGain4_Cur, "i_gain_a"),
            (self.lblGain5_Cur, "i_gain_b"),
            (self.lblGain6_Cur, "i_gain_c"),
        ]
        for lbl, key in mapping:
            lbl.setText(str(cal_data.get(key, "0")))

    def go_back(self):
        if hasattr(self, "timer1"):
            self.timer1.stop()
        if hasattr(self, "instrument") and self.instrument is not None and self.instrument.serial.is_open:
            self.instrument.serial.close()
        if self._calib_window is not None:
            self._calib_window.close()
        if self._parent_window is not None:
            self._parent_window.show()
            self._parent_window.raise_()

    def setupUi(self, MainWindow, parent_window=None, device_ip="", barcode=""):
        self._calib_window = MainWindow
        self._parent_window = parent_window

        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1220, 780)
        MainWindow.setStyleSheet(CALIB_STYLESHEET)

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        root_layout = QtWidgets.QVBoxLayout(self.centralwidget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # A. Üst Beyaz Başlık (64px)
        header = QtWidgets.QFrame(self.centralwidget)
        header.setObjectName("TopHeader")
        header.setFixedHeight(64)
        h_layout = QtWidgets.QHBoxLayout(header)
        h_layout.setContentsMargins(18, 8, 18, 8)
        h_layout.setSpacing(10)

        self.btnBackToMain = QtWidgets.QPushButton(" Ana Ekrana Dön", header)
        self.btnBackToMain.setObjectName("btnBackToMain")
        self.btnBackToMain.setIcon(_load_icon("arrow-left.svg"))
        self.btnBackToMain.setIconSize(QSize(16, 16))
        self.btnBackToMain.clicked.connect(self.go_back)

        h_title = QtWidgets.QLabel("VOLTI-SS3  |  Kalibrasyon", header)
        h_title.setStyleSheet("color: #111C33; font-size: 12pt; font-weight: 800; padding-left: 8px;")

        self.lblCalibDevice = QtWidgets.QLabel(f"Cihaz: {device_ip or '-'}", header)
        self.lblCalibDevice.setStyleSheet("background-color: #F8FAFC; color: #475569; border: 1px solid #E2E8F0; border-radius: 12px; font-weight: 600; font-size: 8.5pt; padding: 3px 10px;")
        self.lblCalibBarcode = QtWidgets.QLabel(f"Barkod: {barcode or '-'}", header)
        self.lblCalibBarcode.setStyleSheet("background-color: #F8FAFC; color: #475569; border: 1px solid #E2E8F0; border-radius: 12px; font-weight: 600; font-size: 8.5pt; padding: 3px 10px;")
        self.lblCalibStatus = QtWidgets.QLabel(header)
        self.set_calib_status("Modbus: Bağlı Değil")

        h_layout.addWidget(self.btnBackToMain)
        h_layout.addWidget(h_title)
        h_layout.addStretch()
        h_layout.addWidget(self.lblCalibDevice)
        h_layout.addWidget(self.lblCalibBarcode)
        h_layout.addWidget(self.lblCalibStatus)
        root_layout.addWidget(header)

        content_wrap = QtWidgets.QWidget(self.centralwidget)
        cw_layout = QtWidgets.QVBoxLayout(content_wrap)
        cw_layout.setContentsMargins(16, 16, 16, 16)
        cw_layout.setSpacing(14)

        # C. 5 Adımlı Kalibrasyon İş Akışı
        steps_card = QtWidgets.QFrame(self.centralwidget)
        steps_card.setObjectName("Card")
        s_layout = QtWidgets.QHBoxLayout(steps_card)
        s_layout.setContentsMargins(12, 10, 12, 10)
        s_layout.setSpacing(8)
        self.calib_step_labels = []
        for idx in range(len(CALIB_STEPS)):
            lbl = QtWidgets.QLabel(steps_card)
            s_layout.addWidget(lbl)
            self.calib_step_labels.append(lbl)
            self.set_calib_step(idx, "pending")
        cw_layout.addWidget(steps_card)

        # B. Referans Enerji Sayacı Bağlantı Paneli (Yatay şerit)
        conn_card = QtWidgets.QFrame(self.centralwidget)
        conn_card.setObjectName("Card")
        conn_card.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        conn_layout = QtWidgets.QHBoxLayout(conn_card)
        conn_layout.setContentsMargins(16, 10, 16, 10)
        conn_layout.setSpacing(10)

        self.lblModbus = QtWidgets.QLabel("Referans Sayaç COM Port:", conn_card)
        self.lblModbus.setStyleSheet("font-weight: 700; color: #111C33;")
        self.cmbModbus = QtWidgets.QComboBox(conn_card)
        self.cmbModbus.setObjectName("cmbModbus")
        self.cmbModbus.setMinimumWidth(140)
        self.btnRefresh = QtWidgets.QPushButton("Portları Yenile", conn_card)
        self.btnRefresh.setObjectName("btnRefresh")
        self.btnConnect_Em = QtWidgets.QPushButton(" Ölçümleri Oku (Bağlan)", conn_card)
        self.btnConnect_Em.setObjectName("btnConnect_Em")
        self.btnConnect_Em.setIcon(_load_icon("activity.svg"))
        self.btnConnect_Em.setIconSize(QSize(16, 16))
        self.btnDisconnect = QtWidgets.QPushButton("Bağlantıyı Kes", conn_card)
        self.btnDisconnect.setObjectName("btnDisconnect")

        conn_layout.addWidget(self.lblModbus)
        conn_layout.addWidget(self.cmbModbus)
        conn_layout.addWidget(self.btnRefresh)
        conn_layout.addStretch()
        conn_layout.addWidget(self.btnConnect_Em)
        conn_layout.addWidget(self.btnDisconnect)
        cw_layout.addWidget(conn_card)

        # D. Tam Genişlikte Ölçüm Tablosu Kartı
        card_table = QtWidgets.QFrame(self.centralwidget)
        card_table.setObjectName("Card")
        t_layout = QtWidgets.QVBoxLayout(card_table)
        t_layout.setContentsMargins(16, 14, 16, 14)
        t_layout.setSpacing(10)
        t_title = QtWidgets.QLabel("3 Faz Gerilim ve Akım Kalibrasyon Tablosu", card_table)
        t_title.setObjectName("CardTitle")
        t_layout.addWidget(t_title)

        grid = QtWidgets.QGridLayout()
        grid.setSpacing(10)

        self.lblEnergymeter = QtWidgets.QLabel("Referans Enerji Sayacı", card_table)
        self.lblbDevice_Values = QtWidgets.QLabel("Cihaz Ölçümü", card_table)
        self.lblCurrentGainHdr = QtWidgets.QLabel("Mevcut Gain", card_table)
        self.lblCalibration = QtWidgets.QLabel("Yeni Gain", card_table)
        self.lblRowStatusHdr = QtWidgets.QLabel("Durum", card_table)

        for col_idx, hdr in enumerate([
            QtWidgets.QLabel("Ölçüm", card_table),
            self.lblEnergymeter,
            self.lblbDevice_Values,
            self.lblCurrentGainHdr,
            self.lblCalibration,
            self.lblRowStatusHdr,
        ]):
            hdr.setStyleSheet("font-weight: 700; color: #475569; font-size: 9.5pt;")
            grid.addWidget(hdr, 0, col_idx)

        self.lblPhase1 = QtWidgets.QLabel("Faz A Gerilim (V)", card_table)
        self.lblPhase2 = QtWidgets.QLabel("Faz B Gerilim (V)", card_table)
        self.lblPhase3 = QtWidgets.QLabel("Faz C Gerilim (V)", card_table)
        self.lblPhaseCurrent1 = QtWidgets.QLabel("Faz A Akım (A)", card_table)
        self.lblPhaseCurrent2 = QtWidgets.QLabel("Faz B Akım (A)", card_table)
        self.lblPhaseCurrent3 = QtWidgets.QLabel("Faz C Akım (A)", card_table)

        self.lbPhase1_Value = QtWidgets.QLabel("0", card_table)
        self.lbPhase2_Value = QtWidgets.QLabel("0", card_table)
        self.lbPhase3_Value = QtWidgets.QLabel("0", card_table)
        self.lblPhase1_Current_Value = QtWidgets.QLabel("0", card_table)
        self.lblPhase2_Current_Value = QtWidgets.QLabel("0", card_table)
        self.lblPhase3_Current_Value = QtWidgets.QLabel("0", card_table)

        self.lblPhase1_Ref = QtWidgets.QLabel("0", card_table)
        self.lblPhase2_Ref = QtWidgets.QLabel("0", card_table)
        self.lblPhase3_Ref = QtWidgets.QLabel("0", card_table)
        self.lblPhase1_Current_Ref = QtWidgets.QLabel("0", card_table)
        self.lblPhase2_Current_Ref = QtWidgets.QLabel("0", card_table)
        self.lblPhase3_Current_Ref = QtWidgets.QLabel("0", card_table)

        self.lblGain1_Cur = QtWidgets.QLabel("0", card_table)
        self.lblGain2_Cur = QtWidgets.QLabel("0", card_table)
        self.lblGain3_Cur = QtWidgets.QLabel("0", card_table)
        self.lblGain4_Cur = QtWidgets.QLabel("0", card_table)
        self.lblGain5_Cur = QtWidgets.QLabel("0", card_table)
        self.lblGain6_Cur = QtWidgets.QLabel("0", card_table)

        self.lblPhase1_Calib = QtWidgets.QLabel("0", card_table)
        self.lblPhase2_Calib = QtWidgets.QLabel("0", card_table)
        self.lblPhase3_Calib = QtWidgets.QLabel("0", card_table)
        self.lblPhase1_Current_Calib = QtWidgets.QLabel("0", card_table)
        self.lblPhase2_Current_Calib = QtWidgets.QLabel("0", card_table)
        self.lblPhase3_Current_Calib = QtWidgets.QLabel("0", card_table)

        self.row_status_labels = [QtWidgets.QLabel("Bekliyor", card_table) for _ in range(6)]

        rows = [
            (self.lblPhase1, self.lbPhase1_Value, self.lblPhase1_Ref, self.lblGain1_Cur, self.lblPhase1_Calib, self.row_status_labels[0]),
            (self.lblPhase2, self.lbPhase2_Value, self.lblPhase2_Ref, self.lblGain2_Cur, self.lblPhase2_Calib, self.row_status_labels[1]),
            (self.lblPhase3, self.lbPhase3_Value, self.lblPhase3_Ref, self.lblGain3_Cur, self.lblPhase3_Calib, self.row_status_labels[2]),
            (self.lblPhaseCurrent1, self.lblPhase1_Current_Value, self.lblPhase1_Current_Ref, self.lblGain4_Cur, self.lblPhase1_Current_Calib, self.row_status_labels[3]),
            (self.lblPhaseCurrent2, self.lblPhase2_Current_Value, self.lblPhase2_Current_Ref, self.lblGain5_Cur, self.lblPhase2_Current_Calib, self.row_status_labels[4]),
            (self.lblPhaseCurrent3, self.lblPhase3_Current_Value, self.lblPhase3_Current_Ref, self.lblGain6_Cur, self.lblPhase3_Current_Calib, self.row_status_labels[5]),
        ]
        for r_idx, (name_lbl, em_lbl, dev_lbl, cur_g, new_g, st_lbl) in enumerate(rows, start=1):
            name_lbl.setStyleSheet("font-weight: 600; color: #111C33;")
            grid.addWidget(name_lbl, r_idx, 0)
            for c_idx, val_lbl in enumerate((em_lbl, dev_lbl, cur_g, new_g, st_lbl), start=1):
                val_lbl.setStyleSheet(
                    "background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 5px; "
                    "padding: 7px 10px; font-weight: 600; color: #111C33;"
                )
                grid.addWidget(val_lbl, r_idx, c_idx)

        t_layout.addLayout(grid)
        cw_layout.addWidget(card_table, 3)

        # E. Alt İşlem Alanı (Yatay Buton Çubuğu)
        action_card = QtWidgets.QFrame(self.centralwidget)
        action_card.setObjectName("Card")
        action_card.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        act_layout = QtWidgets.QHBoxLayout(action_card)
        act_layout.setContentsMargins(16, 10, 16, 10)
        act_layout.setSpacing(12)

        self.btnConnect_device = QtWidgets.QPushButton("Cihaz Verisini Al", action_card)
        self.btnConnect_device.setObjectName("btnConnect_device")
        self.btnCalibrate = QtWidgets.QPushButton("Gain Hesapla", action_card)
        self.btnCalibrate.setObjectName("btnCalibrate")
        self.btnupdateProc = QtWidgets.QPushButton("Dosya Güncelle", action_card)
        self.btnupdateProc.setObjectName("btnupdateProc")

        act_layout.addWidget(self.btnConnect_device)
        act_layout.addStretch()
        act_layout.addWidget(self.btnCalibrate)
        act_layout.addWidget(self.btnupdateProc)
        cw_layout.addWidget(action_card)

        # Alt Log Kartı
        card_log = QtWidgets.QFrame(self.centralwidget)
        card_log.setObjectName("Card")
        log_layout = QtWidgets.QVBoxLayout(card_log)
        log_layout.setContentsMargins(16, 10, 16, 10)
        log_title = QtWidgets.QLabel("Kalibrasyon İşlem Geçmişi", card_log)
        log_title.setObjectName("CardTitle")
        self.msgList = QtWidgets.QListWidget(card_log)
        self.msgList.setObjectName("msgList")
        self.msgList.setMaximumHeight(120)
        log_layout.addWidget(log_title)
        log_layout.addWidget(self.msgList)
        cw_layout.addWidget(card_log, 1)
        root_layout.addWidget(content_wrap)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)
        self.serialPort = QSerialPort()

        self.btnRefresh.clicked.connect(self.refresh)
        self.btnConnect_Em.clicked.connect(self.connectMB)
        self.btnConnect_device.clicked.connect(self.getCalibFile)
        self.btnDisconnect.clicked.connect(self.disConnect)
        self.btnCalibrate.clicked.connect(self.calibration)
        self.btnupdateProc.clicked.connect(self.updateProccess)

        self.btnConnect_Em.setEnabled(False)
        self.btnDisconnect.setEnabled(False)
        self.btnRefresh.setEnabled(False)
        self.btnupdateProc.setEnabled(False)
        self.btnCalibrate.setEnabled(False)

        self._load_current_gains()
        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def MBread(self):
        self.btnConnect_Em.setEnabled(False)
        modbusPort = self.cmbModbus.currentText()
        if modbusPort == "":
            return

        try:
            if not hasattr(self, "instrument") or self.instrument is None or not self.instrument.serial.is_open:
                self.instrument = minimalmodbus.Instrument(modbusPort, 1, mode=minimalmodbus.MODE_RTU)
                self.instrument.serial.baudrate = 19200
                self.instrument.serial.bytesize = 8
                self.instrument.serial.parity = minimalmodbus.serial.PARITY_EVEN
                self.instrument.serial.stopbits = 2
                self.instrument.serial.timeout = 1

            self.phase1 = 3027
            self.phase2 = 3029
            self.phase3 = 3031
            self.phase1_current = 3003
            self.phase2_current = 2999
            self.phase3_current = 3001

            phase1_value = self.instrument.read_float(self.phase1)
            phase2_value = self.instrument.read_float(self.phase2)
            phase3_value = self.instrument.read_float(self.phase3)
            phase1_current_value = self.instrument.read_float(self.phase1_current)
            phase2_current_value = self.instrument.read_float(self.phase2_current)
            phase3_current_value = self.instrument.read_float(self.phase3_current)
        except Exception as err:
            if hasattr(self, "timer1"):
                self.timer1.stop()
            self.set_calib_status("Modbus: Hata", "#FEE2E2", "#BA1A1A")
            self.set_calib_step(0, "error")
            self.log_event("Hata", "Modbus okuma hatası: " + str(err))
            self.btnConnect_Em.setEnabled(True)
            self.btnDisconnect.setEnabled(False)
            return

        self.lbPhase1_Value.setText(str(phase1_value))
        self.lbPhase2_Value.setText(str(phase2_value))
        self.lbPhase3_Value.setText(str(phase3_value))
        self.lblPhase1_Current_Value.setText(str(phase1_current_value))
        self.lblPhase2_Current_Value.setText(str(phase2_current_value))
        self.lblPhase3_Current_Value.setText(str(phase3_current_value))
        self.set_calib_step(0, "done")

        isValid, data = file.fileOP_read(TOFILEPERIODICDATA)
        if isValid:
            self.lblPhase1_Ref.setText(str(data["meterReadings"]["voltageRMS"]["phaseA"]))
            self.lblPhase2_Ref.setText(str(data["meterReadings"]["voltageRMS"]["phaseB"]))
            self.lblPhase3_Ref.setText(str(data["meterReadings"]["voltageRMS"]["phaseC"]))
            self.lblPhase1_Current_Ref.setText(str(data["meterReadings"]["currentRMS"]["phaseA"]))
            self.lblPhase2_Current_Ref.setText(str(data["meterReadings"]["currentRMS"]["phaseB"]))
            self.lblPhase3_Current_Ref.setText(str(data["meterReadings"]["currentRMS"]["phaseC"]))
            self.set_calib_status("Modbus: Bağlı (Okuma Başarılı)", "#DCFCE7", "#15803D")
            self.set_calib_step(1, "done")
            for st in self.row_status_labels:
                st.setText("Okundu")
            self.btnDisconnect.setEnabled(True)
            self.btnConnect_Em.setEnabled(False)
        else:
            self.log_event("Hata", "Dosya açılamadı: " + str(data))

    def getCalibFile(self):
        self.btnConnect_device.setEnabled(False)
        isValid, data = file.fileOP_read(UPDATEDFILE)
        try:
            if isValid:
                currFile = file.getExtension(TOFILEPERIODICDATA)
                calib = ssh(data["ip"], SSH_NAME, SSH_PASS)
                calib.getFile(FROMFILEPERIODICDATA, currFile)
                isOK, periodic = file.fileOP_read(TOFILEPERIODICDATA)
                if isOK:
                    self._load_current_gains()
                    self.set_calib_step(1, "done")
                    self.log_event("Başarı", "latestPeriodicData.json başarıyla alındı.")
                    self.btnRefresh.setEnabled(True)
                    self.btnConnect_device.setEnabled(False)
                else:
                    self.log_event("Hata", "Dosya açılamadı: " + str(periodic))
                    self.btnConnect_device.setEnabled(True)
            else:
                self.log_event("Hata", "updatedData.json açılamadı: " + str(data))
                self.btnConnect_device.setEnabled(True)
        except (paramiko.ssh_exception.NoValidConnectionsError, TimeoutError, paramiko.SSHException, OSError) as err:
            self.set_calib_step(1, "error")
            self.log_event("Hata", "Bağlantı hatası: " + str(err))
            self.btnConnect_device.setEnabled(True)

    def updateProccess(self):
        try:
            isValid, data = file.fileOP_read(UPDATEDFILE)
            if isValid:
                currPerFile = file.getExtension(TOFILEPERIODICDATA)
                currCalibFile = file.getExtension(TOFILECLBRT)
                per = ssh(data["ip"], SSH_NAME, SSH_PASS)
                per.calibFilePerm()
                sendFile = ssh(data["ip"], SSH_NAME, SSH_PASS)
                sendFile.sendFile(currCalibFile, FROMFILECLBRT)
                getNewValues = ssh(data["ip"], SSH_NAME, SSH_PASS)
                getNewValues.getFile(FROMFILEPERIODICDATA, currPerFile)
                isOK, periodicData = file.fileOP_read(TOFILEPERIODICDATA)
                if isOK:
                    self.set_calib_step(3, "done")
                    self.set_calib_step(4, "done")
                    self.log_event("Başarı", "Dosya güncelleme başarılı bir şekilde gerçekleşti.")
                    self.btnConnect_device.setEnabled(True)
                    self.btnupdateProc.setEnabled(False)
                else:
                    self.log_event("Hata", "Dosya açılamadı: " + str(periodicData))
                    self.btnupdateProc.setEnabled(True)
            else:
                self.log_event("Hata", "updatedData.json açılamadı: " + str(data))
                self.btnupdateProc.setEnabled(True)
        except (paramiko.ssh_exception.NoValidConnectionsError, TimeoutError, paramiko.SSHException, OSError) as err:
            self.set_calib_step(3, "error")
            self.log_event("Hata", "Bağlantı hatası: " + str(err))
            self.btnupdateProc.setEnabled(True)
            return

        isValid, updated = file.fileOP_read(TOFILEPERIODICDATA)
        if isValid:
            data["voltage1"] = updated["meterReadings"]["voltageRMS"]["phaseA"]
            data["voltage2"] = updated["meterReadings"]["voltageRMS"]["phaseB"]
            data["voltage3"] = updated["meterReadings"]["voltageRMS"]["phaseC"]
            data["current1"] = updated["meterReadings"]["currentRMS"]["phaseA"]
            data["current2"] = updated["meterReadings"]["currentRMS"]["phaseB"]
            data["current3"] = updated["meterReadings"]["currentRMS"]["phaseC"]
            file.fileOP_write(UPDATEDFILE, data)

        for lbl in (
            self.lblPhase1_Ref, self.lblPhase2_Ref, self.lblPhase3_Ref,
            self.lblPhase1_Current_Ref, self.lblPhase2_Current_Ref, self.lblPhase3_Current_Ref,
            self.lbPhase1_Value, self.lbPhase2_Value, self.lbPhase3_Value,
            self.lblPhase1_Current_Value, self.lblPhase2_Current_Value, self.lblPhase3_Current_Value,
            self.lblPhase1_Calib, self.lblPhase2_Calib, self.lblPhase3_Calib,
            self.lblPhase1_Current_Calib, self.lblPhase2_Current_Calib, self.lblPhase3_Current_Calib,
        ):
            lbl.clear()

    def refresh(self):
        self.cmbModbus.clear()
        serialPortInfo = QSerialPortInfo()
        for serialPort in serialPortInfo.availablePorts():
            self.cmbModbus.addItem(serialPort.portName())
        self.btnConnect_Em.setEnabled(True)
        self.btnRefresh.setEnabled(False)
        self.log_event("Bilgi", "COM portları tarandı.")

    def connectMB(self):
        self.btnConnect_Em.setEnabled(False)
        self.set_calib_status("Modbus: Bağlanıyor...", "#FEF3C7", "#B45309")
        self.timer1 = QTimer()
        self.timer1.setInterval(1000)
        self.timer1.timeout.connect(self.MBread)
        self.timer1.start()
        self.log_event("Bilgi", "Enerjimetre okuma başlatıldı.")

    def calibration(self):
        try:
            isValid, data = file.fileOP_read(TOFILECLBRT)
            if isValid:
                self._load_current_gains()
                ref_u_a = float(self.lblPhase1_Ref.text())
                ref_u_b = float(self.lblPhase2_Ref.text())
                ref_u_c = float(self.lblPhase3_Ref.text())
                ref_i_a = float(self.lblPhase1_Current_Ref.text())
                ref_i_b = float(self.lblPhase2_Current_Ref.text())
                ref_i_c = float(self.lblPhase3_Current_Ref.text())

                if 0 in (ref_u_a, ref_u_b, ref_u_c, ref_i_a, ref_i_b, ref_i_c):
                    self.set_calib_step(2, "error")
                    self.log_event("Hata", "Kalibrasyon hatası: Referans değerler 0 olamaz.")
                    return

                data["u_gain_a"] = round(float(self.lbPhase1_Value.text()) / ref_u_a * data["u_gain_a"])
                data["u_gain_b"] = round(float(self.lbPhase2_Value.text()) / ref_u_b * data["u_gain_b"])
                data["u_gain_c"] = round(float(self.lbPhase3_Value.text()) / ref_u_c * data["u_gain_c"])
                data["i_gain_a"] = round(float(self.lblPhase1_Current_Value.text()) / ref_i_a * data["i_gain_a"])
                data["i_gain_b"] = round(float(self.lblPhase2_Current_Value.text()) / ref_i_b * data["i_gain_b"])
                data["i_gain_c"] = round(float(self.lblPhase3_Current_Value.text()) / ref_i_c * data["i_gain_c"])

                file.fileOP_write(TOFILECLBRT, data)
                self.set_calib_step(2, "done")
                self.log_event("Başarı", "Gain değerleri hesaplandı.")
                self.btnupdateProc.setEnabled(True)
                self.btnCalibrate.setEnabled(False)
            else:
                self.log_event("Hata", "meterCalibration.json açılamadı: " + str(data))
                return
        except (ValueError, ZeroDivisionError) as err:
            self.set_calib_step(2, "error")
            self.log_event("Hata", "Kalibrasyon hesaplama hatası: " + str(err))
            return

        self.lblPhase1_Calib.setText(str(data["u_gain_a"]))
        self.lblPhase2_Calib.setText(str(data["u_gain_b"]))
        self.lblPhase3_Calib.setText(str(data["u_gain_c"]))
        self.lblPhase1_Current_Calib.setText(str(data["i_gain_a"]))
        self.lblPhase2_Current_Calib.setText(str(data["i_gain_b"]))
        self.lblPhase3_Current_Calib.setText(str(data["i_gain_c"]))
        for st in self.row_status_labels:
            st.setText("Hesaplandı")
        if os.path.exists(TOFILEPERIODICDATA):
            os.remove(TOFILEPERIODICDATA)

    def disConnect(self):
        if hasattr(self, "timer1"):
            self.timer1.stop()
        if hasattr(self, "instrument") and self.instrument is not None and self.instrument.serial.is_open:
            self.instrument.serial.close()
        self.cmbModbus.clear()
        self.btnCalibrate.setEnabled(True)
        self.btnDisconnect.setEnabled(False)
        self.set_calib_status("Modbus: Bağlantı Kesildi", "#E2E8F0", "#475569")
        self.log_event("Bilgi", "Enerjimetre bağlantısı kesildi.")

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle("VOLTI-SS3 — Enerji Ölçüm Kalibrasyonu (V2)")
