import oracledb
def probar(dsn, user, pwd):
    try:
        print("Probando:", dsn, user)
        con = oracledb.connect(user=user, password=pwd, dsn=dsn)  
        with con.cursor() as c:
            c.execute("select sys_context('USERENV','SESSION_USER') from dual")
            print("OK como:", c.fetchone()[0])
        con.close()
    except Exception as e:
        print("ERROR:", e)

probar("127.0.0.1:1521/XEPDB1", "DJANGO_GRUPO7", "Grupo72025progra")
