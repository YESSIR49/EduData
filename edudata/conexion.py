import pymysql


def conectar():

    return pymysql.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="",
        database="edudata",
        charset="utf8mb4"
    )


# PRUEBA DE CONEXION

if __name__ == "__main__":

    try:
        conexion = conectar()

        print("Conexion exitosa con MariaDB.")
        print("Base de datos: edudata")

        conexion.close()

        print("Conexion cerrada correctamente.")

    except pymysql.MySQLError as error:

        print("Error de conexion:", error)