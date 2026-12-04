

import paramiko, os

strdata=''
fulldata=''

fileDict = os.path.dirname(__file__)

SSH_NAME = "armbianvolti"
SSH_PASS = "11235813[]armbianvolti"
TOFILECLBRT = r"\meterCalibration.json"
TOFILESESSION = r"\settings.json"
TOFILEPERIODICDATA = r"\latestPeriodicData.json"
TOFILELASTCARDDATA = r"\latestCardData.json"
FROMFILECLBRT = 'meterCalibration.json'
FROMFILESESSION = 'settings.json' 
FROMFILEPERIODICDATA = 'latestPeriodicData.json'
FROMFILELASTCARDDATA = 'latestCardData.json'

class ssh:
    shell = None
    client = None
    transport = None

    def __init__(self, address, username, password):
        print("Connecting to server on ip", str(address) + ".")
        self.client = paramiko.client.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.client.AutoAddPolicy())
        self.client.connect(
            address,
            username=username,
            password=password,
            look_for_keys=False,
            timeout=5,
            banner_timeout=5,
            auth_timeout=5,
        )
        self.transport = paramiko.Transport((address, 22))
        self.transport.banner_timeout = 5
        self.transport.connect(username=username, password=password)
        self.sftp_client = self.client.open_sftp()

    def close_connection(self):
        if self.client is not None:
            self.client.close()
            self.client = None
        if self.transport is not None:
            self.transport.close()
            self.transport = None

    def open_shell(self):
        self.shell = self.client.invoke_shell()

    def send_shell(self, command):
        if(self.shell):
            self.shell.send(command + "\n")
        else:
            print("Shell not opened.")
    def process(self):
        global strdata, fulldata
        while True:
            # Print data when available
            if self.shell is not None and self.shell.recv_ready():
                alldata = self.shell.recv(1024)
                while self.shell.recv_ready():
                    alldata += self.shell.recv(1024)
                strdata = strdata + str(alldata)
                fulldata = fulldata + str(alldata)
                strdata = self.print_lines(strdata) # print all received data except last line

    def print_lines(self, data):
        last_line = data
        if '\n' in data:
            lines = data.splitlines()
            for i in range(0, len(lines)-1):
                print(lines[i])
            last_line = lines[len(lines) - 1]
            if data.endswith('\n'):
                print(last_line)
                last_line = ''
        return last_line
    
    def setPermission(self):
        self.open_shell()
       # self.send_shell('cd /sys/class/gpio/gpio18')
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k chmod 777 /sys/class/gpio/gpio18/value')
        self.close_connection()
        print("fino")

    def calibFilePerm(self):
        self.open_shell()
        # self.send_shell('cd ../../../../')
        # self.send_shell('cd home/armbianvolti')
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k chmod 777 /home/armbianvolti/meterCalibration.json')
        # time.sleep(10)
        self.close_connection()
 
    def getFile(self, fromFile, toFile):
        sftp_client =  self.client.open_sftp()
        sftp_client.get(fromFile, toFile)
        self.close_connection()
    
    def sendFile(self, fromFile, toFile):
        sftp_client =  self.client.open_sftp()
        sftp_client.put(fromFile, toFile)
        self.close_connection()
    
    def logClear(self):
        self.open_shell()
        # self.send_shell('cd ../../../../')
        # self.send_shell('cd home/armbianvolti')
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k rm -r /home/armbianvolti/faultLogs.json')
        self.close_connection()
        
    def reset(self):
        self.open_shell()
        # self.send_shell('cd ../../../../')
        self.execCommand('cd /home/armbianvolti/connectmax-volti-firmware/GPIO ; ./reset.sh')
        self.close_connection()
    
    def deleteCalibData(self):
        self.open_shell()
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k rm -r /home/armbianvolti/meterCalibration.json')
        self.close_connection()
    
    def cardFilePerm(self):
        self.open_shell()
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k chmod 777 /home/armbianvolti/latestCardData.json')
        self.close_connection()
    
    def authorization(self):
        self.open_shell()
        self.execCommand('cd /home/armbianvolti ; python3 auth.py')
        self.close_connection()
        
    def setPermissionUart(self):
        self.open_shell()
        self.execCommand('echo 11235813[]armbianvolti | sudo -S -k chmod 777 /dev/ttyS1')
        self.close_connection()
        
    def execCommand(self, command):
        data = []
        stdin, stdout, stderr = self.client.exec_command(command)
        output = stdout.readline()
        output1 = stdout.readline()
        output2 = stdout.readline()
        output3 = stdout.readline()
        data.append(str(output))
        data.append(str(output1))
        data.append(str(output2))
        data.append(str(output3))
        self.close_connection()
        return data