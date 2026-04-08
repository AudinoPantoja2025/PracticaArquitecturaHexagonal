from src.domain.puertos import RepositorioImagenProducto, RepositorioProducto


def listar_productos(repositorio: RepositorioProducto):
  return repositorio.leer_productos()


def obtener_producto_por_id(repositorio: RepositorioProducto, idproducto: int):
  return repositorio.leer_producto_por_id(idproducto)


def crear_producto(
  repositorio: RepositorioProducto,
  producto: str,
  marca: str,
  precio: float,
):
  return repositorio.crear_producto(producto, marca, precio)


def actualizar_producto(
  repositorio: RepositorioProducto,
  idproducto: int,
  producto: str,
  marca: str,
  precio: float,
):
  return repositorio.actualizar_producto(idproducto, producto, marca, precio)


def eliminar_producto(repositorio: RepositorioProducto, idproducto: int):
  return repositorio.eliminar_producto(idproducto)


def existe_producto(
  repositorio: RepositorioProducto,
  producto: str,
  marca: str,
  excluir_id: int | None = None,
):
  return repositorio.existe_producto(producto, marca, excluir_id)


def listar_imagenes(repositorio: RepositorioImagenProducto):
  return repositorio.leer_imagenes()


def obtener_imagen_por_id(repositorio: RepositorioImagenProducto, imagen_id: str):
  return repositorio.leer_imagen_por_id(imagen_id)


def crear_imagen(
  repositorio: RepositorioImagenProducto,
  producto: str,
  descripcion: str,
  url: str,
  precio: float,
):
  return repositorio.crear_imagen(producto, descripcion, url, precio)


def actualizar_imagen(
  repositorio: RepositorioImagenProducto,
  imagen_id: str,
  producto: str,
  descripcion: str,
  url: str,
  precio: float,
):
  return repositorio.actualizar_imagen(imagen_id, producto, descripcion, url, precio)


def eliminar_imagen(repositorio: RepositorioImagenProducto, imagen_id: str):
  return repositorio.eliminar_imagen(imagen_id)


def existe_imagen_producto(
  repositorio: RepositorioImagenProducto,
  producto: str,
  excluir_id: str | None = None,
):
  return repositorio.existe_imagen_producto(producto, excluir_id)


def existe_imagen_url(
  repositorio: RepositorioImagenProducto,
  url: str,
  excluir_id: str | None = None,
):
  return repositorio.existe_imagen_url(url, excluir_id)
