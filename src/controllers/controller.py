from flask import Blueprint, redirect, render_template, request, url_for
from urllib.parse import urlparse

from src.application.casos_uso import (
  actualizar_imagen,
  actualizar_producto,
  crear_imagen,
  crear_producto,
  eliminar_imagen,
  eliminar_producto,
  existe_imagen_producto,
  existe_imagen_url,
  existe_producto,
  listar_imagenes,
  listar_productos,
  obtener_imagen_por_id,
  obtener_producto_por_id,
)
from src.domain.puertos import RepositorioImagenProducto, RepositorioProducto


def crear_blueprint_productos(
  repositorio_producto: RepositorioProducto,
  repositorio_imagen: RepositorioImagenProducto,
):
  productos_c = Blueprint(
    'productos_c', __name__, template_folder='../templates'
  )

  def _texto_valido(valor: str, minimo: int = 2):
    texto = valor.strip()
    if not texto:
      return False
    if len(texto) < minimo:
      return False
    if texto.isnumeric():
      return False
    return True

  def _precio_valido(valor: str):
    try:
      precio = float(valor)
    except (TypeError, ValueError):
      return None

    if precio <= 0:
      return None

    return precio

  def _url_valida(url: str):
    data = urlparse(url.strip())
    return data.scheme in {"http", "https"} and bool(data.netloc)

  def _render_productos(
    error: str | None = None,
    form_data: dict | None = None,
    force_edit_id: int | None = None,
  ):
    data = listar_productos(repositorio_producto)
    imagenes = listar_imagenes(repositorio_imagen)
    imagenes_por_producto = {
      item.get("producto", "").strip().lower(): item.get("url", "")
      for item in imagenes
    }
    edit_id = force_edit_id if force_edit_id else request.args.get("edit_id", type=int)
    producto_edit = None
    imagen_url_edit = ""
    if edit_id:
      producto_edit = obtener_producto_por_id(repositorio_producto, edit_id)
      if producto_edit:
        imagen_url_edit = imagenes_por_producto.get(
          producto_edit.get("producto", "").strip().lower(),
          "",
        )

    return render_template(
      "productos.html",
      data=data,
      producto_edit=producto_edit,
      imagen_url_edit=imagen_url_edit,
      imagenes_por_producto=imagenes_por_producto,
      error=error,
      form_data=form_data,
    )

  def _buscar_imagen_por_producto(producto: str):
    producto_norm = producto.strip().lower()
    for item in listar_imagenes(repositorio_imagen):
      if item.get("producto", "").strip().lower() == producto_norm:
        return item
    return None

  def _sincronizar_imagen_desde_producto(
    producto: str,
    url: str,
    imagen_existente: dict | None = None,
  ):
    if not url:
      return None

    if imagen_existente:
      descripcion = imagen_existente.get("descripcion") or f"Imagen de {producto}"
      actualizar_imagen(
        repositorio_imagen,
        imagen_existente.get("_id"),
        producto,
        descripcion,
        url,
      )
      return None

    crear_imagen(
      repositorio_imagen,
      producto,
      f"Imagen de {producto}",
      url,
    )
    return None

  def _render_imagenes(
    error: str | None = None,
    form_data: dict | None = None,
    force_edit_id: str | None = None,
  ):
    data2 = listar_imagenes(repositorio_imagen)
    edit_id = force_edit_id if force_edit_id else request.args.get("edit_id", type=str)
    imagen_edit = None
    if edit_id:
      imagen_edit = obtener_imagen_por_id(repositorio_imagen, edit_id)

    return render_template(
      "imagenes_productos.html",
      data2=data2,
      imagen_edit=imagen_edit,
      error=error,
      form_data=form_data,
    )

  @productos_c.route("/productos")
  def obtener_productos():
    return _render_productos()

  @productos_c.route("/productos", methods=["POST"])
  def crear_producto_ruta():
    producto = request.form.get("producto", "").strip()
    marca = request.form.get("marca", "").strip()
    precio_raw = request.form.get("precio", "").strip()
    url_imagen = request.form.get("url_imagen", "").strip()
    precio = _precio_valido(precio_raw)
    imagen_existente = _buscar_imagen_por_producto(producto)

    form_data = {
      "producto": producto,
      "marca": marca,
      "precio": precio_raw,
      "url_imagen": url_imagen,
    }

    if not _texto_valido(producto):
      return _render_productos(
        "El campo producto debe ser texto valido (no vacio, no numerico).",
        form_data,
      )

    if not _texto_valido(marca):
      return _render_productos(
        "El campo marca debe ser texto valido (no vacio, no numerico).",
        form_data,
      )

    if precio is None:
      return _render_productos(
        "El precio debe ser numerico y mayor a 0.",
        form_data,
      )

    if existe_producto(repositorio_producto, producto, marca):
      return _render_productos(
        "Ya existe un producto con el mismo nombre y marca.",
        form_data,
      )

    if url_imagen and not _url_valida(url_imagen):
      return _render_productos(
        "La URL de la imagen no es valida.",
        form_data,
      )

    if url_imagen:
      if imagen_existente and existe_imagen_url(
        repositorio_imagen,
        url_imagen,
        imagen_existente.get("_id"),
      ):
        return _render_productos(
          "La URL ya existe en otro registro de imagen.",
          form_data,
        )

      if not imagen_existente and existe_imagen_url(repositorio_imagen, url_imagen):
        return _render_productos(
          "La URL ya existe en otro registro de imagen.",
          form_data,
        )

    crear_producto(repositorio_producto, producto, marca, precio)
    _sincronizar_imagen_desde_producto(producto, url_imagen, imagen_existente)

    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/productos/editar/<int:idproducto>", methods=["POST"])
  def actualizar_producto_ruta(idproducto: int):
    producto_actual = obtener_producto_por_id(repositorio_producto, idproducto)
    if not producto_actual:
      return redirect(url_for("productos_c.obtener_productos"))

    producto = request.form.get("producto", "").strip()
    marca = request.form.get("marca", "").strip()
    precio_raw = request.form.get("precio", "").strip()
    url_imagen = request.form.get("url_imagen", "").strip()
    precio = _precio_valido(precio_raw)
    imagen_existente = _buscar_imagen_por_producto(producto_actual.get("producto", ""))
    if not imagen_existente:
      imagen_existente = _buscar_imagen_por_producto(producto)

    form_data = {
      "producto": producto,
      "marca": marca,
      "precio": precio_raw,
      "url_imagen": url_imagen,
    }

    if not _texto_valido(producto):
      return _render_productos(
        "El campo producto debe ser texto valido (no vacio, no numerico).",
        form_data,
        idproducto,
      )

    if not _texto_valido(marca):
      return _render_productos(
        "El campo marca debe ser texto valido (no vacio, no numerico).",
        form_data,
        idproducto,
      )

    if precio is None:
      return _render_productos(
        "El precio debe ser numerico y mayor a 0.",
        form_data,
        idproducto,
      )

    if existe_producto(repositorio_producto, producto, marca, idproducto):
      return _render_productos(
        "Ya existe un producto con el mismo nombre y marca.",
        form_data,
        idproducto,
      )

    if url_imagen and not _url_valida(url_imagen):
      return _render_productos(
        "La URL de la imagen no es valida.",
        form_data,
        idproducto,
      )

    if url_imagen:
      if imagen_existente and existe_imagen_url(
        repositorio_imagen,
        url_imagen,
        imagen_existente.get("_id"),
      ):
        return _render_productos(
          "La URL ya existe en otro registro de imagen.",
          form_data,
          idproducto,
        )

      if not imagen_existente and existe_imagen_url(repositorio_imagen, url_imagen):
        return _render_productos(
          "La URL ya existe en otro registro de imagen.",
          form_data,
          idproducto,
        )

    actualizar_producto(repositorio_producto, idproducto, producto, marca, precio)
    _sincronizar_imagen_desde_producto(producto, url_imagen, imagen_existente)

    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/productos/eliminar/<int:idproducto>", methods=["POST"])
  def eliminar_producto_ruta(idproducto: int):
    eliminar_producto(repositorio_producto, idproducto)
    return redirect(url_for("productos_c.obtener_productos"))

  @productos_c.route("/imagenes_productos")
  def obtener_imagenes():
    return _render_imagenes()

  @productos_c.route("/imagenes_productos", methods=["POST"])
  def crear_imagen_ruta():
    producto = request.form.get("producto", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    url = request.form.get("url", "").strip()

    form_data = {
      "producto": producto,
      "descripcion": descripcion,
      "url": url,
    }

    if not _texto_valido(producto):
      return _render_imagenes(
        "El campo producto debe ser texto valido (no vacio, no numerico).",
        form_data,
      )

    if not _texto_valido(descripcion, minimo=5):
      return _render_imagenes(
        "La descripcion debe tener al menos 5 caracteres y no ser numerica.",
        form_data,
      )

    if not _url_valida(url):
      return _render_imagenes(
        "La URL de la imagen no es valida.",
        form_data,
      )

    if existe_imagen_producto(repositorio_imagen, producto):
      return _render_imagenes(
        "Ya existe una imagen para ese producto.",
        form_data,
      )

    if existe_imagen_url(repositorio_imagen, url):
      return _render_imagenes(
        "La URL ya existe en otro registro.",
        form_data,
      )

    crear_imagen(repositorio_imagen, producto, descripcion, url)

    return redirect(url_for("productos_c.obtener_imagenes"))

  @productos_c.route("/imagenes_productos/editar/<string:imagen_id>", methods=["POST"])
  def actualizar_imagen_ruta(imagen_id: str):
    producto = request.form.get("producto", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    url = request.form.get("url", "").strip()

    form_data = {
      "producto": producto,
      "descripcion": descripcion,
      "url": url,
    }

    if not _texto_valido(producto):
      return _render_imagenes(
        "El campo producto debe ser texto valido (no vacio, no numerico).",
        form_data,
        imagen_id,
      )

    if not _texto_valido(descripcion, minimo=5):
      return _render_imagenes(
        "La descripcion debe tener al menos 5 caracteres y no ser numerica.",
        form_data,
        imagen_id,
      )

    if not _url_valida(url):
      return _render_imagenes(
        "La URL de la imagen no es valida.",
        form_data,
        imagen_id,
      )

    if existe_imagen_producto(repositorio_imagen, producto, imagen_id):
      return _render_imagenes(
        "Ya existe una imagen para ese producto.",
        form_data,
        imagen_id,
      )

    if existe_imagen_url(repositorio_imagen, url, imagen_id):
      return _render_imagenes(
        "La URL ya existe en otro registro.",
        form_data,
        imagen_id,
      )

    actualizar_imagen(
      repositorio_imagen,
      imagen_id,
      producto,
      descripcion,
      url,
    )

    return redirect(url_for("productos_c.obtener_imagenes"))

  @productos_c.route("/imagenes_productos/eliminar/<string:imagen_id>", methods=["POST"])
  def eliminar_imagen_ruta(imagen_id: str):
    eliminar_imagen(repositorio_imagen, imagen_id)
    return redirect(url_for("productos_c.obtener_imagenes"))

  return productos_c






