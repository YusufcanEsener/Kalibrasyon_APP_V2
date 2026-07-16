import pypyodbc


def connect():
    try:
        db = pypyodbc.connect(
            'Driver={SQL Server};'
            'Server=sapsrv;'
            'Database=SERTPLAS_ARALIKLI;'
            'UID=sa;'
            'PWD=Eropa2018!;'
            )
        return True, db
    except pypyodbc.DatabaseError as err:
        return False, str(err)
    


class db_Process():
    
    def UPDATE(self, values):
        valid, db = connect()
        if valid:
            try:
                sql_command = f"UPDATE IGN1 \
                            SET IGN1.U_IPAdres = '{values[0]}' \
                            ,IGN1.U_MacAdresi = '{values[1]}' \
                            ,IGN1.U_Parola = '{values[2]}' \
                            ,IGN1.U_CihazID = '{values[3]}' \
                            ,IGN1.U_Faz1Amper = '{values[7]}' \
                            ,IGN1.U_Faz1Volt = '{values[4]}' \
                            ,IGN1.U_Faz2Amper = '{values[8]}' \
                            ,IGN1.U_Faz2Volt = '{values[5]}' \
                            ,IGN1.U_Faz3Amper = '{values[9]}' \
                            ,IGN1.U_Faz3Volt = '{values[6]}' \
                            ,IGN1.U_TestCount = '{values[11]}'\
                            ,IGN1.U_Test1 = '{values[12]}'\
                            ,IGN1.U_Test2 = '{values[13]}'\
                            ,IGN1.U_Test3 = '{values[14]}'\
                            ,IGN1.U_Test4 = '{values[15]}'\
                            ,IGN1.U_Test5 = '{values[16]}'\
                            from IGN1\
                            inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode\
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode\
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode\
                            WHERE IGN1.DocEntry = (select top 1 T0.DocEntry from IGN1 T0\
                            inner JOIN OITL ON OITL.DocEntry=T0.DocEntry and OITL.ItemCode=T0.ItemCode\
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode\
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode\
                            where OBTN.DistNumber = '{values[10]}'\
                            order by T0.DocEntry desc) and OBTN.DistNumber = '{values[10]}'"
                db.cursor().execute(sql_command)
                db.commit()
                return True, "Kayıt Başarılı"
            except pypyodbc.Error as err:
                return False, str(err)
        else:
            return valid, db
    
    def SELECT(self, values):
        valid, db = connect()
        if valid:
            try:
                sql_command = f"SELECT IGN1.U_TestCount\
                            from IGN1\
                            inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode\
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode\
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode\
                            WHERE \
                            OBTN.DistNumber = '{values[10]}'"
                imlec = db.cursor().execute(sql_command)
                count = imlec.fetchall()
                data = 0
                if  count[0] == "None":
                    data == 0
                    print("count boş geldi ve 0 değeri atandı ")
                else:
                    for i in count:
                        if str(i[0]) == "None":
                            data = str(i[0])
                            data = 0
                        else:
                            data = int(i[0])
                return True, data
            
            except pypyodbc.Error as err:
                return False, str(err)
            


    def selecet_test_data(self, count,values):
        valid, db = connect()
        if valid:
            try:
                a=0
                data_list= []
                while(a<int(count)):
                    dynamic_field ="U_Test"+str(a + 1)
                    sql_command = f"SELECT IGN1.{dynamic_field}\
                                from IGN1\
                                inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode\
                                inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode\
                                inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode\
                                WHERE \
                                OBTN.DistNumber = '{values[10]}'"
                    imlec = db.cursor().execute(sql_command)
                    readData = imlec.fetchall()
                    data = 0
                    a=a+1
                    for i in readData:
                        if str(i[0]) == "None":
                            data = str(i[0])
                            data = 0
                        else:
                            data = str(i[0])
                            data_list.append(data)
                    
                    print(data)
                print(data_list)
                
                if(a == 0):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[c,c,c,c,c]
                    return h  
                elif(a==1):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[data_list[0],c,c,c,c]
                    return h
                elif (a==2):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[data_list[0],data_list[1],c,c,c]
                    return h
                elif (a==3):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[data_list[0],data_list[1],data_list[2],c,c]
                    return h
                elif (a==4):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[data_list[0],data_list[1],data_list[2],data_list[3],c]
                    return h
                elif (a==5):
                    c='0,0,0,0,0,0,0,0'
                    h=[5]
                    h=[data_list[0],data_list[1],data_list[2],data_list[3],data_list[4]]
                    return h
                
            except pypyodbc.Error as err:
                print("Veri yok")
                return str(err)