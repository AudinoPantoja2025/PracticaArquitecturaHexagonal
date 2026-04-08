from typing import Protocol


class RepositorioProducto(Protocol):

  def leer_productos(self):
    ...

  def leer_producto_por_id(self, idproducto: int):
    ...

  def crear_producto(self, producto: str, marca: str, precio: float):
    ...

  def actualizar_producto(
    self,
    idproducto: int,
    producto: str,
    marca: str,
    precio: float,
  ):
    ...

  def eliminar_producto(self, idproducto: int):
    ...

  def existe_producto(
    self,
    producto: str,
    marca: str,
    excluir_id: int | None = None,
  ):
    ...


class RepositorioImagenProducto(Protocol):

  def leer_imagenes(self):
    ...

  def leer_imagen_por_id(self, imagen_id: str):
    ...

  def crear_imagen(
    self,
    producto: str,
    descripcion: str,
    url: str,
    precio: float,
  ):
    ...

  def actualizar_imagen(
    self,
    imagen_id: str,
    producto: str,
    descripcion: str,
    url: str,
    precio: float,
  ):
    ...

  def eliminar_imagen(self, imagen_id: str):
    ...

  def existe_imagen_producto(
    self,
    producto: str,
    excluir_id: str | None = None,
  ):
    ...

  def existe_imagen_url(self, url: str, excluir_id: str | None = None):
    ...
