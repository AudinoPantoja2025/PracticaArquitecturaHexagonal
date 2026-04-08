import re

from bson import ObjectId

from src.config.mongo_connection import get_mongo_connection
from src.config.mysql_connection import get_mysql_connection


class ProductoMysql:

  @staticmethod
  def leer_productos():
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute("SELECT * FROM producto AS p")
      datos = cursor.fetchall()
    connection.close()

    return datos

  @staticmethod
  def leer_producto_por_id(idproducto: int):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        "SELECT * FROM producto WHERE idproducto = %s",
        (idproducto,),
      )
      dato = cursor.fetchone()
    connection.close()

    return dato

  @staticmethod
  def crear_producto(producto: str, marca: str, precio: float):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        "INSERT INTO producto (producto, marca, precio) VALUES (%s, %s, %s)",
        (producto, marca, precio),
      )
      connection.commit()
      nuevo_id = cursor.lastrowid
    connection.close()

    return nuevo_id

  @staticmethod
  def actualizar_producto(
    idproducto: int,
    producto: str,
    marca: str,
    precio: float,
  ):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute(
        """
        UPDATE producto
        SET producto = %s, marca = %s, precio = %s
        WHERE idproducto = %s
        """,
        (producto, marca, precio, idproducto),
      )
      connection.commit()
      filas = cursor.rowcount
    connection.close()

    return filas

  @staticmethod
  def eliminar_producto(idproducto: int):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      cursor.execute("DELETE FROM producto WHERE idproducto = %s", (idproducto,))
      connection.commit()
      filas = cursor.rowcount
    connection.close()

    return filas

  @staticmethod
  def existe_producto(
    producto: str,
    marca: str,
    excluir_id: int | None = None,
  ):
    connection = get_mysql_connection()
    with connection.cursor() as cursor:
      if excluir_id is None:
        cursor.execute(
          """
          SELECT COUNT(*) AS total
          FROM producto
          WHERE LOWER(TRIM(producto)) = LOWER(TRIM(%s))
            AND LOWER(TRIM(marca)) = LOWER(TRIM(%s))
          """,
          (producto, marca),
        )
      else:
        cursor.execute(
          """
          SELECT COUNT(*) AS total
          FROM producto
          WHERE LOWER(TRIM(producto)) = LOWER(TRIM(%s))
            AND LOWER(TRIM(marca)) = LOWER(TRIM(%s))
            AND idproducto <> %s
          """,
          (producto, marca, excluir_id),
        )
      total = cursor.fetchone()["total"]
    connection.close()

    return total > 0


class ImagenProductoMongo:

  @staticmethod
  def _to_public(doc: dict | None):
    if not doc:
      return None

    resultado = dict(doc)
    resultado["_id"] = str(resultado["_id"])
    return resultado

  @staticmethod
  def leer_imagenes():
    db = get_mongo_connection()
    docs = list(db.producto.find({}))
    imagenes = [ImagenProductoMongo._to_public(doc) for doc in docs]

    return imagenes

  @staticmethod
  def leer_imagen_por_id(imagen_id: str):
    db = get_mongo_connection()
    doc = db.producto.find_one({"_id": ObjectId(imagen_id)})
    return ImagenProductoMongo._to_public(doc)

  @staticmethod
  def crear_imagen(
    producto: str,
    descripcion: str,
    url: str,
    precio: float,
  ):
    db = get_mongo_connection()
    resultado = db.producto.insert_one({
      "producto": producto,
      "descripcion": descripcion,
      "url": url,
      "precio": precio,
    })
    return str(resultado.inserted_id)

  @staticmethod
  def actualizar_imagen(
    imagen_id: str,
    producto: str,
    descripcion: str,
    url: str,
    precio: float,
  ):
    db = get_mongo_connection()
    resultado = db.producto.update_one(
      {"_id": ObjectId(imagen_id)},
      {
        "$set": {
          "producto": producto,
          "descripcion": descripcion,
          "url": url,
          "precio": precio,
        }
      },
    )
    return resultado.modified_count

  @staticmethod
  def eliminar_imagen(imagen_id: str):
    db = get_mongo_connection()
    resultado = db.producto.delete_one({"_id": ObjectId(imagen_id)})
    return resultado.deleted_count

  @staticmethod
  def existe_imagen_producto(
    producto: str,
    excluir_id: str | None = None,
  ):
    db = get_mongo_connection()
    filtro = {"producto": {"$regex": f"^{re.escape(producto)}$", "$options": "i"}}

    if excluir_id:
      filtro["_id"] = {"$ne": ObjectId(excluir_id)}

    return db.producto.count_documents(filtro) > 0

  @staticmethod
  def existe_imagen_url(url: str, excluir_id: str | None = None):
    db = get_mongo_connection()
    filtro = {"url": {"$regex": f"^{re.escape(url)}$", "$options": "i"}}

    if excluir_id:
      filtro["_id"] = {"$ne": ObjectId(excluir_id)}

    return db.producto.count_documents(filtro) > 0
