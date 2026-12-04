# -*- coding: utf-8 -*-

import os
from datetime import datetime
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QTimer, QSize
from PyQt5.QtSerialPort import QSerialPortInfo
from calibration import *
from fileOP import FILE_Operation, UPDATEDFILE

file = FILE_Operation()
ICON_DIR = os.path.join(os.path.dirname(__file__), "assets", "icons")


def _load_icon(name):
    return QtGui.QIcon(os.path.join(ICON_DIR, name))

APP_STYLESHEET = """
QMainWindow, QWidget#centralwidget {
    background-color: #F3F4F6;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9.5pt;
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
QFrame#SubCard {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}
QLabel#CardTitle {
    font-size: 10.5pt;
    font-weight: 700;
    color: #111C33;
}
QLabel#SectionLabel {
    font-size: 8.5pt;
    font-weight: 700;
    color: #64748B;
}
QPushButton {
    background-color: #FFFFFF;
    color: #111C33;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 600;
    min-height: 30px;
}
QPushButton:hover {
    background-color: #F8FAFC;
    border-color: #94A3B8;
}
QPushButton:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}
QPushButton#btnRefresh, QPushButton#btnTestAuth, QPushButton#btnFullAuto {
    background-color: #003E80;
    color: #FFFFFF;
    border: none;
}
QPushButton#btnRefresh:hover, QPushButton#btnTestAuth:hover, QPushButton#btnFullAuto:hover {
    background-color: #1E56A0;
}
QPushButton#btnRefresh:disabled, QPushButton#btnTestAuth:disabled {
    background-color: #CBD5E1;
    color: #64748B;
}
QPushButton#btnReset {
    background-color: #FEF2F2;
    color: #BA1A1A;
    border: 1px solid #FECACA;
}
QPushButton#btnReset:hover {
    background-color: #FEE2E2;
}
QPushButton#btnReset:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}
QPushButton#btnkaydet {
    background-color: #FFFFFF;
    color: #15803D;
    border: 1px solid #BBF7D0;
}
QPushButton#btnkaydet:hover {
    background-color: #F0FDF4;
}
QPushButton#btnkaydet:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}
QLineEdit, QComboBox, QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 5px 8px;
    color: #111C33;
}
QLineEdit:read-only {
    background-color: #F8FAFC;
    color: #475569;
}
"""

STATUS_COLORS = {
    "idle": ("#F8FAFC", "#475569", "#E2E8F0"),
    "connecting": ("#FEF3C7", "#B45309", "#FDE68A"),
    "connected": ("#DCFCE7", "#15803D", "#BBF7D0"),
    "error": ("#FEE2E2", "#BA1A1A", "#FECACA"),
    "working": ("#DBEAFE", "#1E56A0", "#BFDBFE"),
}

STEP_DEFS = [
    "Cihaz Bulundu",
    "SSH Bağlantısı",
    "MAC Adresi Okundu",
    "Dosyalar Alındı",
    "Yetkilendirme",
    "Kalibrasyon",
    "Test İşlemi",
    "Veritabanına Kayıt",
]


class Ui_MainWindow(QtWidgets.QWidget):
    def openWindow(self):
        self.window = QtWidgets.QMainWindow()
        self.ui = Ui_Calibration()
        self.ui.setupUi(self.window, parent_window=self._main_window, device_ip=self.lnip.text(), barcode=self.lnsernmr.text())
        self.window.show()

    def updateStatus(self, component, state, message=None):
        component_map = {
            "device": self.lblStatusDevice,
            "ssh": self.lblStatusSSH,
            "modbus": self.lblStatusModbus,
            "db": self.lblStatusDB,
            "process": self.lblStatusProcess,
        }
        state_style_map = {
            "pending": ("idle", "Bekleniyor"),
            "scanning": ("working", "Taranıyor"),
            "found": ("idle", "Cihaz Bulundu"),
            "selected": ("working", "Cihaz Seçildi"),
            "port_selected": ("idle", "Port Seçildi"),
            "connecting": ("connecting", "Bağlanıyor"),
            "connected": ("connected", "Bağlı"),
            "disconnected": ("connecting", "Bağlantı Kesildi"),
            "error": ("error", "Hata"),
            "unreachable": ("error", "Erişilemiyor"),
            "working": ("working", "İşlem Sürüyor"),
            "op_success": ("connected", "İşlem Başarılı"),
        }
        if component not in component_map or state not in state_style_map:
            return False
        style_key, default_txt = state_style_map[state]
        self.set_status_badge(component_map[component], style_key, message or default_txt)
        return True

    def set_status_badge(self, label, state, text):
        bg, fg, border = STATUS_COLORS.get(state, STATUS_COLORS["idle"])
        dot = "●"
        label.setText(f"{dot}  {text}")
        label.setStyleSheet(
            f"background-color: {bg}; color: {fg}; border: 1px solid {border}; "
            f"border-radius: 12px; padding: 3px 10px; font-weight: 600; font-size: 8.5pt;"
        )

    def set_step_state(self, index, state, detail=None):
        if not hasattr(self, "step_cards") or index < 0 or index >= len(self.step_cards):
            return
        card, num_lbl, title_lbl, status_lbl = self.step_cards[index]
        if state == "done":
            card_bg, card_bd = "#F0FDF4", "#15803D"
            num_bg, num_fg = "#15803D", "#FFFFFF"
            st_txt, st_fg = detail or "Tamamlandı", "#15803D"
        elif state == "in_progress":
            card_bg, card_bd = "#EFF6FF", "#003E80"
            num_bg, num_fg = "#003E80", "#FFFFFF"
            st_txt, st_fg = detail or "Devam Ediyor", "#003E80"
        elif state == "error":
            card_bg, card_bd = "#FEF2F2", "#BA1A1A"
            num_bg, num_fg = "#BA1A1A", "#FFFFFF"
            st_txt, st_fg = detail or "Hata", "#BA1A1A"
        else:
            card_bg, card_bd = "#F8FAFC", "#E2E8F0"
            num_bg, num_fg = "#E2E8F0", "#64748B"
            st_txt, st_fg = detail or "Bekliyor", "#64748B"

        card.setStyleSheet(f"background-color: {card_bg}; border: 1px solid {card_bd}; border-radius: 8px;")
        num_lbl.setStyleSheet(f"background-color: {num_bg}; color: {num_fg}; border-radius: 11px; font-weight: 700; font-size: 8.5pt;")
        title_lbl.setStyleSheet("color: #111C33; font-weight: 600; font-size: 9pt; border: none; background: transparent;")
        status_lbl.setText(st_txt)
        status_lbl.setStyleSheet(f"color: {st_fg}; font-size: 8pt; font-weight: 500; border: none; background: transparent;")

    def reset_steps(self):
        for i in range(len(STEP_DEFS)):
            self.set_step_state(i, "pending")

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

    def _update_clock(self):
        if hasattr(self, "lblClock"):
            self.lblClock.setText(datetime.now().strftime("%H:%M:%S\n%d.%m.%Y"))

    def setupUi(self, MainWindow):
        self._main_window = MainWindow
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1360, 820)
        MainWindow.setStyleSheet(APP_STYLESHEET)

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        root_layout = QtWidgets.QVBoxLayout(self.centralwidget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. Üst Beyaz Bar (64px)
        header = QtWidgets.QFrame(self.centralwidget)
        header.setObjectName("TopHeader")
        header.setFixedHeight(64)
        h_layout = QtWidgets.QHBoxLayout(header)
        h_layout.setContentsMargins(18, 8, 18, 8)
        h_layout.setSpacing(10)

        logo_box = QtWidgets.QLabel(header)
        logo_box.setFixedSize(36, 36)
        logo_box.setAlignment(QtCore.Qt.AlignCenter)
        logo_box.setPixmap(_load_icon("zap.svg").pixmap(20, 20))
        logo_box.setStyleSheet("background-color: #003E80; border-radius: 8px;")
        h_layout.addWidget(logo_box)

        brand_col = QtWidgets.QVBoxLayout()
        brand_col.setSpacing(0)
        brand_top = QtWidgets.QHBoxLayout()
        brand_top.setSpacing(6)
        b_title = QtWidgets.QLabel("VOLTI-SS3", header)
        b_title.setStyleSheet("font-size: 12pt; font-weight: 800; color: #111C33;")
        b_tag = QtWidgets.QLabel("EOL Test & Kalibrasyon", header)
        b_tag.setStyleSheet("background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0; border-radius: 4px; padding: 1px 6px; font-size: 8pt; font-weight: 600;")
        brand_top.addWidget(b_title)
        brand_top.addWidget(b_tag)
        b_sub = QtWidgets.QLabel("EV Şarj Cihazı Üretim Sonu Test Sistemi", header)
        b_sub.setStyleSheet("font-size: 8pt; color: #64748B;")
        brand_col.addLayout(brand_top)
        brand_col.addWidget(b_sub)
        h_layout.addLayout(brand_col)
        h_layout.addStretch()

        self.lblStatusDevice = QtWidgets.QLabel(header)
        self.lblStatusSSH = QtWidgets.QLabel(header)
        self.lblStatusModbus = QtWidgets.QLabel(header)
        self.lblStatusDB = QtWidgets.QLabel(header)
        self.lblStatusProcess = QtWidgets.QLabel(header)
        for lbl in (self.lblStatusDevice, self.lblStatusSSH, self.lblStatusModbus, self.lblStatusDB):
            h_layout.addWidget(lbl)
        h_layout.addStretch()
        h_layout.addWidget(self.lblStatusProcess)

        self.lblClock = QtWidgets.QLabel(header)
        self.lblClock.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.lblClock.setStyleSheet("color: #475569; font-size: 8.5pt; font-weight: 600; padding-left: 8px;")
        h_layout.addWidget(self.lblClock)

        self.updateStatus("device", "pending", "Cihaz: Bekleniyor")
        self.updateStatus("ssh", "pending", "SSH: Bekleniyor")
        self.updateStatus("modbus", "pending", "Modbus: Bekleniyor")
        self.updateStatus("db", "pending", "Veritabanı: Bekleniyor")
        self.updateStatus("process", "pending", "Durum: Bekleniyor")

        self._clock_timer = QTimer(MainWindow)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

        root_layout.addWidget(header)

        # 2. İçerik Alanı (padding: 16px, 12 kolonlu grid: Sol 4, Sağ 8)
        content_wrap = QtWidgets.QWidget(self.centralwidget)
        content_layout = QtWidgets.QVBoxLayout(content_wrap)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(14)

        main_grid = QtWidgets.QGridLayout()
        main_grid.setSpacing(14)
        main_grid.setColumnStretch(0, 4)
        main_grid.setColumnStretch(1, 8)

        # SOL KOLON (4 kolon): Ağ Cihazı ve Bağlantı Kartı
        card_net = QtWidgets.QFrame(content_wrap)
        card_net.setObjectName("Card")
        net_layout = QtWidgets.QVBoxLayout(card_net)
        net_layout.setContentsMargins(16, 14, 16, 14)
        net_layout.setSpacing(10)

        net_hdr = QtWidgets.QHBoxLayout()
        net_title = QtWidgets.QLabel("Ağ Cihazı ve Bağlantı", card_net)
        net_title.setObjectName("CardTitle")
        net_ico = QtWidgets.QLabel(card_net)
        net_ico.setPixmap(_load_icon("network.svg").pixmap(18, 18))
        self.btnRefresh = QtWidgets.QPushButton(" Cihazları Tara", card_net)
        self.btnRefresh.setObjectName("btnRefresh")
        self.btnRefresh.setIcon(_load_icon("radar.svg"))
        self.btnRefresh.setIconSize(QSize(16, 16))
        net_hdr.addWidget(net_ico)
        net_hdr.addWidget(net_title)
        net_hdr.addStretch()
        net_hdr.addWidget(self.btnRefresh)
        net_layout.addLayout(net_hdr)

        lbl_found = QtWidgets.QLabel("Bulunan Ağ Cihazları", card_net)
        lbl_found.setObjectName("SectionLabel")
        self.listView = QtWidgets.QListWidget(card_net)
        self.listView.setObjectName("listView")
        self.listView.setMinimumHeight(210)
        net_layout.addWidget(lbl_found)
        net_layout.addWidget(self.listView, 1)

        # Seçili Cihaz Bilgileri Alt Kartı
        sub_dev = QtWidgets.QFrame(card_net)
        sub_dev.setObjectName("SubCard")
        sub_layout = QtWidgets.QVBoxLayout(sub_dev)
        sub_layout.setContentsMargins(12, 10, 12, 10)
        sub_layout.setSpacing(8)
        sub_hdr = QtWidgets.QHBoxLayout()
        sub_title = QtWidgets.QLabel("Seçili Cihaz Bilgileri", sub_dev)
        sub_title.setStyleSheet("font-weight: 700; font-size: 9pt; color: #111C33; border: none;")
        sub_hdr.addWidget(sub_title)
        sub_hdr.addStretch()
        sub_layout.addLayout(sub_hdr)

        dev_grid = QtWidgets.QGridLayout()
        dev_grid.setSpacing(6)
        self.lnip = QtWidgets.QLineEdit(sub_dev)
        self.lnip.setReadOnly(True)
        self.lnip.setPlaceholderText("-")
        self.lnmac = QtWidgets.QLineEdit(sub_dev)
        self.lnmac.setObjectName("lnmac")
        self.lnmac.setReadOnly(True)
        self.lnmac.setPlaceholderText("-")
        self.lnchargeid = QtWidgets.QLineEdit(sub_dev)
        self.lnchargeid.setReadOnly(True)
        self.lnchargeid.setPlaceholderText("Henüz okunmadı")
        self.lnpass = QtWidgets.QLineEdit(sub_dev)
        self.lnpass.setObjectName("lnpass")
        self.lnpass.setReadOnly(True)
        self.lnpass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.lnpass.setPlaceholderText("-")

        self.label = QtWidgets.QLabel("MAC Adresi", sub_dev)
        self.label_2 = QtWidgets.QLabel("Parola", sub_dev)
        dev_grid.addWidget(QtWidgets.QLabel("IP Adresi", sub_dev), 0, 0)
        dev_grid.addWidget(self.label, 0, 1)
        dev_grid.addWidget(self.lnip, 1, 0)
        dev_grid.addWidget(self.lnmac, 1, 1)
        dev_grid.addWidget(QtWidgets.QLabel("Cihaz Kimliği", sub_dev), 2, 0)
        dev_grid.addWidget(self.label_2, 2, 1)
        dev_grid.addWidget(self.lnchargeid, 3, 0)
        dev_grid.addWidget(self.lnpass, 3, 1)
        sub_layout.addLayout(dev_grid)
        net_layout.addWidget(sub_dev)

        main_grid.addWidget(card_net, 0, 0)

        # SAĞ KOLON (8 kolon): Barkod + 2x4 Üretim Test Akışı + 3 Sütunlu Operasyon Kontrolleri
        right_col = QtWidgets.QVBoxLayout()
        right_col.setSpacing(14)

        # 1. Barkod ve Ürün Kimliği Kartı (Yatay, kompakt)
        card_bc = QtWidgets.QFrame(content_wrap)
        card_bc.setObjectName("Card")
        card_bc.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        bc_main = QtWidgets.QVBoxLayout(card_bc)
        bc_main.setContentsMargins(16, 10, 16, 12)
        bc_main.setSpacing(6)
        bc_hdr = QtWidgets.QHBoxLayout()
        bc_ico = QtWidgets.QLabel(card_bc)
        bc_ico.setPixmap(_load_icon("barcode.svg").pixmap(18, 18))
        bc_title = QtWidgets.QLabel("Barkod ve Ürün Kimliği", card_bc)
        bc_title.setObjectName("CardTitle")
        bc_hdr.addWidget(bc_ico)
        bc_hdr.addWidget(bc_title)
        bc_hdr.addStretch()
        bc_main.addLayout(bc_hdr)

        bc_row = QtWidgets.QHBoxLayout()
        bc_row.setSpacing(12)
        bc_left = QtWidgets.QVBoxLayout()
        self.label_3 = QtWidgets.QLabel("Ürün Barkodu", card_bc)
        self.label_3.setObjectName("SectionLabel")
        bc_input_row = QtWidgets.QHBoxLayout()
        self.lnsernmr = QtWidgets.QLineEdit(card_bc)
        self.lnsernmr.setObjectName("lnsernmr")
        self.lnsernmr.setMaxLength(120)
        self.lnsernmr.setPlaceholderText("Barkod okutun...")
        self.btnCall = QtWidgets.QPushButton("Barkod Oku", card_bc)
        self.btnCall.setObjectName("btnCall")
        bc_input_row.addWidget(self.lnsernmr, 1)
        bc_input_row.addWidget(self.btnCall)
        bc_left.addWidget(self.label_3)
        bc_left.addLayout(bc_input_row)

        bc_right = QtWidgets.QFrame(card_bc)
        bc_right.setObjectName("SubCard")
        bc_right.setMinimumWidth(240)
        bcr_layout = QtWidgets.QVBoxLayout(bc_right)
        bcr_layout.setContentsMargins(12, 8, 12, 8)
        bcr_lbl = QtWidgets.QLabel("Ürün Seri Numarası (tagID)", bc_right)
        bcr_lbl.setStyleSheet("font-size: 8pt; color: #64748B; border: none;")
        self.lblSerialDisplay = QtWidgets.QLabel("Henüz okunmadı", bc_right)
        self.lblSerialDisplay.setStyleSheet("font-size: 12pt; font-weight: 700; color: #475569; border: none;")
        bcr_layout.addWidget(bcr_lbl)
        bcr_layout.addWidget(self.lblSerialDisplay)

        bc_row.addLayout(bc_left, 2)
        bc_row.addWidget(bc_right, 1)
        bc_main.addLayout(bc_row)
        right_col.addWidget(card_bc)

        # 2. Üretim Test Akışı Kartı (2x4 Grid - 8 Adım)
        card_flow = QtWidgets.QFrame(content_wrap)
        card_flow.setObjectName("Card")
        card_flow.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        flow_layout = QtWidgets.QVBoxLayout(card_flow)
        flow_layout.setContentsMargins(16, 12, 16, 12)
        flow_layout.setSpacing(10)
        flow_hdr = QtWidgets.QHBoxLayout()
        flow_ico = QtWidgets.QLabel(card_flow)
        flow_ico.setPixmap(_load_icon("workflow.svg").pixmap(18, 18))
        flow_title = QtWidgets.QLabel("Üretim Test Akışı", card_flow)
        flow_title.setObjectName("CardTitle")
        self.lblStepCounter = QtWidgets.QLabel("Adım 0 / 8 — Cihaz bekleniyor", card_flow)
        self.lblStepCounter.setStyleSheet("color: #64748B; font-size: 8.5pt; font-weight: 600;")
        flow_hdr.addWidget(flow_ico)
        flow_hdr.addWidget(flow_title)
        flow_hdr.addStretch()
        flow_hdr.addWidget(self.lblStepCounter)
        flow_layout.addLayout(flow_hdr)

        flow_grid = QtWidgets.QGridLayout()
        flow_grid.setSpacing(8)
        self.step_cards = []
        for idx, name in enumerate(STEP_DEFS):
            sc = QtWidgets.QFrame(card_flow)
            sc_l = QtWidgets.QHBoxLayout(sc)
            sc_l.setContentsMargins(10, 8, 10, 8)
            sc_l.setSpacing(8)
            num_lbl = QtWidgets.QLabel(str(idx + 1), sc)
            num_lbl.setFixedSize(22, 22)
            num_lbl.setAlignment(QtCore.Qt.AlignCenter)
            txt_col = QtWidgets.QVBoxLayout()
            txt_col.setSpacing(1)
            t_lbl = QtWidgets.QLabel(name, sc)
            s_lbl = QtWidgets.QLabel("Bekliyor", sc)
            txt_col.addWidget(t_lbl)
            txt_col.addWidget(s_lbl)
            sc_l.addWidget(num_lbl)
            sc_l.addLayout(txt_col, 1)
            flow_grid.addWidget(sc, idx // 4, idx % 4)
            self.step_cards.append((sc, num_lbl, t_lbl, s_lbl))
            self.set_step_state(idx, "pending")
        flow_layout.addLayout(flow_grid)
        right_col.addWidget(card_flow)

        # 3. Operasyon Kontrolleri Kartı (3 Sütunlu)
        card_ops = QtWidgets.QFrame(content_wrap)
        card_ops.setObjectName("Card")
        card_ops.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Maximum)
        ops_layout = QtWidgets.QVBoxLayout(card_ops)
        ops_layout.setContentsMargins(16, 12, 16, 12)
        ops_layout.setSpacing(10)
        ops_hdr = QtWidgets.QHBoxLayout()
        ops_ico = QtWidgets.QLabel(card_ops)
        ops_ico.setPixmap(_load_icon("sliders.svg").pixmap(18, 18))
        ops_title = QtWidgets.QLabel("Operasyon Kontrolleri", card_ops)
        ops_title.setObjectName("CardTitle")
        ops_hdr.addWidget(ops_ico)
        ops_hdr.addWidget(ops_title)
        ops_hdr.addStretch()
        ops_layout.addLayout(ops_hdr)

        ops_cols = QtWidgets.QHBoxLayout()
        ops_cols.setSpacing(16)

        # Sütun 1: Cihaz İşlemleri
        col1 = QtWidgets.QVBoxLayout()
        col1.setSpacing(6)
        c1_lbl = QtWidgets.QLabel("Cihaz İşlemleri", card_ops)
        c1_lbl.setObjectName("SectionLabel")
        col1.addWidget(c1_lbl)
        c1_grid = QtWidgets.QGridLayout()
        c1_grid.setSpacing(6)
        self.btnGetFile = QtWidgets.QPushButton("Dosya Al", card_ops)
        self.btnGetFile.setObjectName("btnGetFile")
        self.btnAuth = QtWidgets.QPushButton("Otorizasyon", card_ops)
        self.btnAuth.setObjectName("btnAuth")
        self.btnAuthPerm = QtWidgets.QPushButton("Auth İzin", card_ops)
        self.btnAuthPerm.setObjectName("btnAuthPerm")
        self.btnReset = QtWidgets.QPushButton("Reset", card_ops)
        self.btnReset.setObjectName("btnReset")
        self.btnClear = QtWidgets.QPushButton("Temizle", card_ops)
        self.btnClear.setObjectName("btnClear")
        c1_grid.addWidget(self.btnGetFile, 0, 0)
        c1_grid.addWidget(self.btnAuth, 0, 1)
        c1_grid.addWidget(self.btnAuthPerm, 0, 2)
        c1_grid.addWidget(self.btnReset, 1, 0)
        c1_grid.addWidget(self.btnClear, 1, 1)
        col1.addLayout(c1_grid)
        ops_cols.addLayout(col1, 4)

        # Sütun 2: Test İşlemleri
        col2 = QtWidgets.QVBoxLayout()
        col2.setSpacing(6)
        c2_lbl = QtWidgets.QLabel("Test İşlemleri", card_ops)
        c2_lbl.setObjectName("SectionLabel")
        col2.addWidget(c2_lbl)
        c2_grid = QtWidgets.QGridLayout()
        c2_grid.setSpacing(6)
        self.btnTestAuth = QtWidgets.QPushButton("Test Oto.", card_ops)
        self.btnTestAuth.setObjectName("btnTestAuth")
        self.btnTestRst = QtWidgets.QPushButton("Test Rst", card_ops)
        self.btnTestRst.setObjectName("btnTestRst")
        self.btnkaydet = QtWidgets.QPushButton("KAYDET", card_ops)
        self.btnkaydet.setObjectName("btnkaydet")
        c2_grid.addWidget(self.btnTestAuth, 0, 0)
        c2_grid.addWidget(self.btnTestRst, 0, 1)
        c2_grid.addWidget(self.btnkaydet, 1, 0, 1, 2)
        col2.addLayout(c2_grid)
        ops_cols.addLayout(col2, 3)

        # Sütun 3: Bağlantı ve Kalibrasyon
        col3 = QtWidgets.QVBoxLayout()
        col3.setSpacing(6)
        c3_lbl = QtWidgets.QLabel("Bağlantı ve Kalibrasyon", card_ops)
        c3_lbl.setObjectName("SectionLabel")
        col3.addWidget(c3_lbl)
        com_row = QtWidgets.QHBoxLayout()
        self.btnOpenCom = QtWidgets.QPushButton("Ekran Bağlan", card_ops)
        self.btnOpenCom.setObjectName("btnOpenCom")
        self.cmbCom = QtWidgets.QComboBox(card_ops)
        self.cmbCom.setObjectName("cmbCom")
        com_row.addWidget(self.btnOpenCom, 1)
        com_row.addWidget(self.cmbCom, 1)
        self.btnCalib = QtWidgets.QPushButton(" Kalibrasyon", card_ops)
        self.btnCalib.setObjectName("btnCalib")
        self.btnCalib.setIcon(_load_icon("sliders.svg"))
        self.btnCalib.setIconSize(QSize(15, 15))
        self.btnFullAuto = QtWidgets.QPushButton("FULL OTOMASYON", card_ops)
        self.btnFullAuto.setObjectName("btnFullAuto")
        col3.addLayout(com_row)
        col3.addWidget(self.btnCalib)
        col3.addWidget(self.btnFullAuto)
        ops_cols.addLayout(col3, 3)

        ops_layout.addLayout(ops_cols)
        right_col.addWidget(card_ops)
        right_col.addStretch(1)

        main_grid.addLayout(right_col, 0, 1)
        content_layout.addLayout(main_grid, 4)

        # 3. Alt Canlı Olay Günlüğü Kartı
        card_log = QtWidgets.QFrame(content_wrap)
        card_log.setObjectName("Card")
        log_layout = QtWidgets.QVBoxLayout(card_log)
        log_layout.setContentsMargins(16, 10, 16, 10)
        log_hdr = QtWidgets.QHBoxLayout()
        log_ico = QtWidgets.QLabel(card_log)
        log_ico.setPixmap(_load_icon("terminal.svg").pixmap(18, 18))
        log_title = QtWidgets.QLabel("Canlı Olay Günlüğü", card_log)
        log_title.setObjectName("CardTitle")
        legend = QtWidgets.QLabel("● Başarı   ● Bilgi   ● Uyarı   ● Hata", card_log)
        legend.setStyleSheet("color: #64748B; font-size: 8.5pt; font-weight: 600;")
        log_hdr.addWidget(log_ico)
        log_hdr.addWidget(log_title)
        log_hdr.addStretch()
        log_hdr.addWidget(legend)
        log_layout.addLayout(log_hdr)

        self.msgList = QtWidgets.QListWidget(card_log)
        self.msgList.setObjectName("msgList")
        self.msgList.setMaximumHeight(110)
        log_layout.addWidget(self.msgList)
        content_layout.addWidget(card_log, 1)

        root_layout.addWidget(content_wrap)

        self.label_4 = QtWidgets.QLabel(self.centralwidget)
        self.label_4.setObjectName("label_4")
        self.label_4.hide()

        self.btnOpenCom.clicked.connect(self.refresh)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(MainWindow)
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle("VOLTI-SS3 — EOL Test & Kalibrasyon (V2)")

    def refresh(self):
        self.cmbCom.clear()
        serialPortInfo = QSerialPortInfo()
        for serialPort in serialPortInfo.availablePorts():
            self.cmbCom.addItem(serialPort.portName())
        modbusPort = self.cmbCom.currentText()
        if modbusPort == "":
            self.set_status_badge(self.lblStatusModbus, "error", "Modbus: Port Yok")
            self.log_event("Uyarı", "Bilgisayarda uygun COM port bulunamadı.")
            return

        self.updateStatus("modbus", "port_selected", f"Modbus: Port Seçildi ({modbusPort})")
        self.log_event("Bilgi", f"COM port seçildi: {modbusPort}")
        self.btnkaydet.setEnabled(True)
        self.btnOpenCom.setEnabled(False)

    def takeinputs(self):
        isValid, data = file.fileOP_read(UPDATEDFILE)
        name, done1 = QtWidgets.QInputDialog.getText(self, 'Barkod', 'Barkod / Seri Numarası Giriniz:')
        if done1:
            self.lnsernmr.setText(str(name))
            if self.lnsernmr.text() != "":
                self.lblSerialDisplay.setText(self.lnsernmr.text())
                self.btnClear.setEnabled(True)
                self.btnCall.setEnabled(False)
                self.log_event("Başarı", f"Barkod girildi: {self.lnsernmr.text()}")
            else:
                self.log_event("Uyarı", "Barkod alanı boş bırakıldı.")
            if isValid:
                data["tagID"] = self.lnsernmr.text()
                file.fileOP_write(UPDATEDFILE, data)
