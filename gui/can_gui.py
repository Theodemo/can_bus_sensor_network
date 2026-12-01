#! /usr/bin/python3
import sys
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow, QVBoxLayout, QAction, QLCDNumber, QLabel, QHBoxLayout, QPushButton, QLineEdit

import can

import cubegl


nameport='/dev/ttyACM0'
baudrate=115200

CAN_BUS_NUMBER = 0
########################################################################
class MainWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)

        
 
        # Elements de l'IHM
        self.setMinimumSize(1800, 900)    
        self.setWindowTitle("IHM") 

        self.switch_state= 0
        self.moteur_state= 0
        self.list_phi =[0,0,0]
        self.list_theta =[0,0,0]
        self.list_psi =[0,0,0]
        menubar= self.menuBar()

        quit = QAction("Quit",self) 
        menubar.addAction(quit)
        menubar.triggered[QAction].connect(self.close)

        #Elements Anemo
        self.lcd_anemo = QLCDNumber(self)
        self.label_anemo = QLabel("Vitesse du Vent (km/h)", self)
        self.label_anemo.setAlignment(Qt.AlignCenter)
        self.label_anemo.setStyleSheet("font-size: 20px;")

        #Elements Capteur de Lumière

        self.lcd_lum = QLCDNumber(self)
        self.label_lum = QLabel("Dernière Intensité Lumineuse Enregistré (lux)", self)
        self.label_lum.setAlignment(Qt.AlignCenter)
        self.label_lum.setStyleSheet("font-size: 15px;")

        #Elements Capteur de distance
        self.lcd_dist = QLCDNumber(self)
        self.label_dist = QLabel("Dernière Distance Enregistré (mm)", self)
        self.label_dist.setAlignment(Qt.AlignCenter)
        self.label_dist.setStyleSheet("font-size: 20px;")

        send_can_switch = QPushButton("Allumer/Eteindre le Moteur")
        send_can_switch.clicked.connect(self.sendSwitchStatusCAN)

        self.lcd_temp = QLCDNumber(self)
        self.label_temp = QLabel("Température (°C)", self)
        self.label_temp.setAlignment(Qt.AlignCenter)
        self.label_temp.setStyleSheet("font-size: 20px;")

        self.lcd_pression = QLCDNumber(self)
        self.label_pression = QLabel("Pression (hPa)", self)
        self.label_pression.setAlignment(Qt.AlignCenter)
        self.label_pression.setStyleSheet("font-size: 20px;")

        self.lcd_hum = QLCDNumber(self)
        self.label_hum = QLabel("Humidité (%)", self)
        self.label_hum.setAlignment(Qt.AlignCenter)
        self.label_hum.setStyleSheet("font-size: 20px;")

        self.lcd_phi = QLCDNumber(self)
        self.label_phi = QLabel("Angle Phi (°)", self)
        self.label_phi.setAlignment(Qt.AlignCenter)
        self.label_phi.setStyleSheet("font-size: 20px;")

        self.lcd_theta = QLCDNumber(self)
        self.label_theta = QLabel("Angle Theta (°)", self)
        self.label_theta.setAlignment(Qt.AlignCenter)
        self.label_theta.setStyleSheet("font-size: 20px;")

        self.lcd_psi = QLCDNumber(self)
        self.label_psi = QLabel("Angle Psi (°)", self)
        self.label_psi.setAlignment(Qt.AlignCenter)
        self.label_psi.setStyleSheet("font-size: 20px;")


        self.edit_vitesse = QLineEdit()
        self.label_edit_vitesse = QLabel("Vitesse du moteur")

        self.minimum_vitesse = QLineEdit()
        self.label_minimum_vitesse = QLabel("Vitesse Minimal pour allumage moteur")

        
  
        # Disposition des Elements
        widget = QWidget()
        self.setCentralWidget(widget)
        widget.setBaseSize(900,900)


        ameno_layout= QHBoxLayout()
        ameno_layout.addWidget(self.label_anemo)
        ameno_layout.addWidget(self.lcd_anemo)

        lum_layout= QHBoxLayout()
        lum_layout.addWidget(self.label_lum)
        lum_layout.addWidget(self.lcd_lum)

        dist_layout= QHBoxLayout()
        dist_layout.addWidget(self.label_dist)
        dist_layout.addWidget(self.lcd_dist)

        send_can = QPushButton("Changer entre Lumière/Distance")
        send_can.clicked.connect(self.sendSwitchStatusCAN)

        temp_layout= QHBoxLayout()
        temp_layout.addWidget(self.label_temp)
        temp_layout.addWidget(self.lcd_temp)

        pression_layout= QHBoxLayout()
        pression_layout.addWidget(self.label_pression)
        pression_layout.addWidget(self.lcd_pression)

        hum_layout= QHBoxLayout()
        hum_layout.addWidget(self.label_hum)
        hum_layout.addWidget(self.lcd_hum)
        
        phi_layout= QHBoxLayout()
        phi_layout.addWidget(self.label_phi)
        phi_layout.addWidget(self.lcd_phi)

        theta_layout= QHBoxLayout()
        theta_layout.addWidget(self.label_theta)
        theta_layout.addWidget(self.lcd_theta)

        psi_layout= QHBoxLayout()
        psi_layout.addWidget(self.label_psi)
        psi_layout.addWidget(self.lcd_psi)

        self.cube = cubegl.GLWidget()

        send_can_moteur = QPushButton("Allumer le moteur")
        send_can_moteur.clicked.connect(self.sendMoteurStatusCAN)

        edit_vitesse_layout= QHBoxLayout()
        edit_vitesse_layout.addWidget(self.label_edit_vitesse)
        edit_vitesse_layout.addWidget(self.edit_vitesse)

        send_can_moteur_vitesse = QPushButton("Valider le changement")
        send_can_moteur_vitesse.clicked.connect(self.sendMoteurVitesseCAN)

        minimum_vitesse_layout= QHBoxLayout()
        minimum_vitesse_layout.addWidget(self.label_minimum_vitesse)
        minimum_vitesse_layout.addWidget(self.minimum_vitesse)

        send_can_anemo_vitesse = QPushButton("Valider le changement")
        send_can_anemo_vitesse.clicked.connect(self.sendAnemoVitesseCAN)

        data_layout = QVBoxLayout()

        data_layout.addLayout(ameno_layout)
        data_layout.addLayout(lum_layout)
        data_layout.addLayout(dist_layout)
        data_layout.addWidget(send_can)
        data_layout.addLayout(temp_layout)
        data_layout.addLayout(pression_layout)
        data_layout.addLayout(hum_layout)
        data_layout.addLayout(phi_layout)
        data_layout.addLayout(theta_layout)
        data_layout.addLayout(psi_layout)
        data_layout.addWidget(send_can_moteur)
        data_layout.addLayout(edit_vitesse_layout)
        data_layout.addWidget(send_can_moteur_vitesse)
        data_layout.addLayout(minimum_vitesse_layout)
        data_layout.addWidget(send_can_anemo_vitesse)

        main_layout =QVBoxLayout(widget)
        main_layout.addLayout(data_layout)
        main_layout.addWidget(self.cube)

        
        
        #Setup CAN
        self.bus = can.interface.Bus(channel=f"can{CAN_BUS_NUMBER}", bustype='socketcan')

        #Setup Timer
        self.timer_anemo = QTimer()
        self.timer_anemo.timeout.connect(self.readCanDataAnemo)
        self.timer_anemo.start(1)

    def readCanDataAnemo(self):
        message = self.bus.recv(timeout=0.1)
        if message is not None:
            if message.arbitration_id == 10:
                value = int.from_bytes(message.data, byteorder='big')
                self.list_phi.insert(0,value/10)
                self.list_phi.pop()
                self.lcd_phi.display((self.list_phi[0]+self.list_phi[1]+self.list_phi[2])/3)
                self.cube.setRotX((self.list_phi[0]+self.list_phi[1]+self.list_phi[2])/3)
            elif message.arbitration_id == 11:
                value = int.from_bytes(message.data, byteorder='big')
                self.list_theta.insert(0,value/10)
                self.list_theta.pop()
                self.lcd_theta.display((self.list_theta[0]+self.list_theta[1]+self.list_theta[2])/3)
                self.cube.setRotY((self.list_theta[0]+self.list_theta[1]+self.list_theta[2])/3)
            elif message.arbitration_id == 12:
                value = int.from_bytes(message.data, byteorder='big')
                self.list_psi.insert(0,value/10)
                self.list_psi.pop()
                self.lcd_psi.display((self.list_psi[0]+self.list_psi[1]+self.list_psi[2])/3)
                self.cube.setRotZ((self.list_psi[0]+self.list_psi[1]+self.list_psi[2])/3)
            elif message.arbitration_id == 19:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_lum.display(value)
            elif message.arbitration_id == 20:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_dist.display(value)
            elif message.arbitration_id == 21:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_temp.display(value/1000)
            elif message.arbitration_id == 22:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_pression.display(value/1000)
            elif message.arbitration_id == 23:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_hum.display(value/1000)
            elif message.arbitration_id == 24:
                value = int.from_bytes(message.data, byteorder='big')
                self.lcd_anemo.display(value)   
            self.cube.updateGL()
            

    def sendSwitchStatusCAN(self):
        self.switch_state= (self.switch_state+1)%2
        frame_to_write = can.Message(
            arbitration_id=0x4,
            data=[self.switch_state],
            is_extended_id=False
        )
        self.bus.send(frame_to_write)

    def sendMoteurStatusCAN(self):
        self.moteur_state= (self.moteur_state+1)%2
        frame_to_write = can.Message(
            arbitration_id=0x1,
            data=[self.moteur_state],
            is_extended_id=False
        )
        self.bus.send(frame_to_write)

    def sendMoteurVitesseCAN(self):
        text_to_send =  self.edit_vitesse.text()
        

        if text_to_send.isdigit() :
            if int(text_to_send)<256:
                frame_to_write = can.Message(
                    arbitration_id=0x2,
                    data=[int(text_to_send)],
                    is_extended_id=False
                )
                self.bus.send(frame_to_write)

    def sendAnemoVitesseCAN(self):
        text_to_send =  self.minimum_vitesse.text()
        

        if text_to_send.isdigit() :
            if int(text_to_send)<61:
                frame_to_write = can.Message(
                    arbitration_id=0x3,
                    data=[int(text_to_send)],
                    is_extended_id=False
                )
                self.bus.send(frame_to_write)

 
def inverse_byte(byte):
        return ~byte & 0xFF
########################################################################
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
########################################################################