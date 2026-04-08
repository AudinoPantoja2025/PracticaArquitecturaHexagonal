use('mercancia');

db.producto.deleteMany({});
db.producto.createIndex({ producto: 1 }, { unique: true });
db.producto.createIndex({ url: 1 }, { unique: true });
db.producto.insertMany([


{
  producto: 'teclado mecánico',
  descripcion: 'descripción de teclado',
  url: 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS3OTKrnx6Hs3Sji4nsu76XmINJdlUi1OPDEg&s',
  precio: 55000.00
},

{
  producto: 'monitor 24 pulgadas',
  descripcion: 'descripción de monitor',
  url: 'https://exitocol.vtexassets.com/arquivos/ids/22922241/monitor-pc-24-pulgadas.jpg?v=638521930797130000',
  precio: 900000.00
},


{
  producto: 'iphone',
  descripcion: 'descripción de iphone',
  url: 'https://www.apple.com/v/iphone/home/cj/images/meta/iphone__bh930eyjnj0i_og.png?202604020923',
  precio: 1420000.00
},
{
  producto: 'Impresora',
  descripcion: 'Impresora láser',
  url: 'https://impresoras.com.co/wp-content/uploads/2021/11/Impresora-HP-Laser-107w-Inicio-I-impresoras.com_.co_.jpg',
  precio: Double('1000000')
},

]);


use('mercancia');
db.producto.find();
