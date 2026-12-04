import minimalmodbus

class MBus():
    def connect(com):
        instrument = minimalmodbus.Instrument(com,1,mode=minimalmodbus.MODE_RTU)
        instrument.serial.baudrate = 19200        # Baud
        instrument.serial.bytesize = 8
        instrument.serial.parity   = minimalmodbus.serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout  = 1   

        try:
        ## Read temperature (PV = ProcessValue) ##
            value0 = instrument.read_register(0x0001, 0)
            value1 = instrument.read_register(0x0002, 0)
            value2 = instrument.read_register(0x0003, 0)
            value3 = instrument.read_register(0x0004, 0)
            value4 = instrument.read_register(0x0005, 0)
            value5 = instrument.read_register(0x0006, 0)
            value6 = instrument.read_register(0x0007, 0)
            value7 = instrument.read_register(0x0008, 0)
            return [ value0, value1, value2, value3, value4, value5, value6, value7 ]
        finally:
            if instrument.serial and instrument.serial.is_open:
                instrument.serial.close()