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
                sql_command = """UPDATE IGN1
                            SET IGN1.U_IPAdres = ?
                            ,IGN1.U_MacAdresi = ?
                            ,IGN1.U_Parola = ?
                            ,IGN1.U_CihazID = ?
                            ,IGN1.U_Faz1Amper = ?
                            ,IGN1.U_Faz1Volt = ?
                            ,IGN1.U_Faz2Amper = ?
                            ,IGN1.U_Faz2Volt = ?
                            ,IGN1.U_Faz3Amper = ?
                            ,IGN1.U_Faz3Volt = ?
                            ,IGN1.U_TestCount = ?
                            ,IGN1.U_Test1 = ?
                            ,IGN1.U_Test2 = ?
                            ,IGN1.U_Test3 = ?
                            ,IGN1.U_Test4 = ?
                            ,IGN1.U_Test5 = ?
                            from IGN1
                            inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode
                            WHERE IGN1.DocEntry = (select top 1 T0.DocEntry from IGN1 T0
                            inner JOIN OITL ON OITL.DocEntry=T0.DocEntry and OITL.ItemCode=T0.ItemCode
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode
                            where OBTN.DistNumber = ?
                            order by T0.DocEntry desc) and OBTN.DistNumber = ?"""
                params = (
                    values[0], values[1], values[2], values[3],
                    values[7], values[4], values[8], values[5],
                    values[9], values[6], values[11],
                    values[12], values[13], values[14], values[15], values[16],
                    values[10], values[10]
                )
                db.cursor().execute(sql_command, params)
                db.commit()
                return True, "Kayıt Başarılı"
            except pypyodbc.Error as err:
                return False, str(err)
            finally:
                db.close()
        else:
            return valid, db
    
    def SELECT(self, values):
        valid, db = connect()
        if valid:
            try:
                sql_command = """SELECT IGN1.U_TestCount
                            from IGN1
                            inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode
                            inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode
                            inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode
                            WHERE OBTN.DistNumber = ?"""
                imlec = db.cursor().execute(sql_command, (values[10],))
                count = imlec.fetchall()
                data = 0
                if not count or count[0][0] is None or str(count[0][0]) == "None":
                    data = 0
                    print("count boş geldi ve 0 değeri atandı ")
                else:
                    for i in count:
                        if i[0] is None or str(i[0]) == "None":
                            data = 0
                        else:
                            data = int(i[0])
                return True, data
            
            except pypyodbc.Error as err:
                return False, str(err)
            finally:
                db.close()
            


    def selecet_test_data(self, count,values):
        valid, db = connect()
        if valid:
            try:
                a = 0
                data_list = []
                while a < int(count):
                    dynamic_field = "U_Test" + str(a + 1)
                    sql_command = f"""SELECT IGN1.{dynamic_field}
                                from IGN1
                                inner JOIN OITL ON OITL.DocEntry=IGN1.DocEntry and OITL.ItemCode=IGN1.ItemCode
                                inner JOIN ITL1 ON ITL1.LogEntry=OITL.LogEntry and ITL1.ItemCode=OITL.ItemCode
                                inner JOIN OBTN ON OBTN.AbsEntry=ITL1.MdAbsEntry and OBTN.ItemCode=ITL1.ItemCode
                                WHERE OBTN.DistNumber = ?"""
                    imlec = db.cursor().execute(sql_command, (values[10],))
                    readData = imlec.fetchall()
                    data = 0
                    a = a + 1
                    for i in readData:
                        if i[0] is None or str(i[0]) == "None":
                            data = 0
                        else:
                            data = str(i[0])
                            data_list.append(data)

                default_val = '0,0,0,0,0,0,0,0'
                h = [default_val] * 5
                for idx in range(min(len(data_list), 5)):
                    h[idx] = data_list[idx]
                return h

            except pypyodbc.Error as err:
                print("Veri yok")
                return str(err)
            finally:
                db.close()