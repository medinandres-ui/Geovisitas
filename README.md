# GeoVisitas

Aplicación estática para visitas técnicas rurales. No necesita servidor propio, base de datos ni clave de Google. Incluye mapa Leaflet, calles OpenStreetMap, imágenes Esri, navegación externa y registro local de visitas.

## 1. Datos y privacidad

32 registros, 30 ubicaciones únicas, 22 iniciales y 10 reemplazos. Conversión de grados/minutos/segundos a grados decimales: grados + minutos/60 + segundos/3600; oeste negativo. WGS84 supuesto, sin transformación de datum. La extensión rectangular de Colombia es una comprobación aproximada, no una verificación de límites oficiales. Alertas: 13/14 y 23/24 comparten coordenadas; 23/24/31 están a más de 20 km de la mediana espacial. No se corrigieron puntos. El municipio de cada predio no consta en el Excel; se muestra Por verificar. Se mantienen las grafías de las veredas, salvo espacios y mayúsculas. Se retiró una referencia a un apellido del predio 6 y un correo del 17; nombres, cédulas y teléfonos no se exportan. Las indicaciones y observaciones restantes pueden identificar viviendas; revisa y autoriza su publicación antes de subir. Si no tienes autorización, publica solo en un servicio con autenticación real o usa el sitio localmente. Un repositorio privado no garantiza que su sitio Pages sea privado.

## 2. Publicación en GitHub Pages

1. Descomprime GeoVisitas.zip. Abre https://github.com/ y accede a tu cuenta.
2. Pulsa New repository, nombre `geovisitas`. Selecciona Public únicamente si tienes autorización para publicar los datos. Pulsa Create repository.
3. En el repositorio, selecciona uploading an existing file (o Add file > Upload files). Arrastra el contenido de la carpeta GeoVisitas, conservando subcarpetas; no arrastres la carpeta exterior. Confirma que index.html está en la raíz. Si tu sistema oculta .nojekyll y .gitignore, no son imprescindibles para ejecutar el sitio, aunque conviene subirlos. Nunca subas el Excel ni exportaciones privadas.
4. Pulsa Commit changes. Ve a Settings > Pages > Build and deployment. Selecciona Deploy from a branch, rama main, carpeta /(root), Save.
5. Cuando GitHub muestre Visit site, abre ese enlace. Su forma habitual es https://TU-USUARIO.github.io/geovisitas/ . El enlace real depende de tu cuenta y de que el despliegue termine correctamente.
6. En el celular, abre el enlace HTTPS. Permite la ubicación al pulsar Mi ubicación. Comprueba los puntos antes de usar las rutas.

## 3. Actualizar Excel

Instala Python 3 desde https://www.python.org/downloads/ (en Windows marca Add Python to PATH). Abre la carpeta GeoVisitas en el Explorador, escribe `cmd` en la barra de dirección y presiona Enter. Ejecuta:

```bat
py -m pip install -r requirements.txt
py scripts/excel_a_json.py "C:\ruta\archivo.xlsx" --detalles-revisados
```

En macOS/Linux usa `python3` en lugar de `py`. El argumento --detalles-revisados incluye campos de texto libre: revisa manualmente los datos personales antes de emplearlo. Si lo omites, no se exportan indicaciones ni observaciones. El Excel debe mantener la hoja COORDENADAS y encabezados NUMERO, VEREDA, COORDENADAS; MUNICIPIO es opcional. Si añades municipio, el filtro se poblará automáticamente. Formato aceptado: GMS con hemisferios o latitud,longitud decimal con punto decimal. No acepta coordenadas planas: requieren identificar CRS y transformar antes. Si cambia el formato, adapta el script. No reutilices códigos de predios para otras viviendas: los estados se asocian al código.

Revisa data/validacion.json (errores, alertas y conteos). Las filas inválidas no se incluyen en el mapa. No publiques si hay errores sin resolver. Revisa data/predios.json en busca de datos sensibles. En GitHub abre data, sube los dos JSON y confirma reemplazo en la rama main. Al volver a abrir con conexión, la aplicación solicita datos nuevos y actualiza la caché.

## 4. Uso local y celular

Para probar sin publicar, desde la carpeta ejecuta `py -m http.server 8000` y abre http://localhost:8000/ en el mismo equipo. No funciona correctamente abriendo index.html por doble clic (fetch requiere HTTP). La geolocalización y PWA requieren HTTPS o localhost. Para celular usa el enlace Pages. Android Chrome: menú ⋮ > Añadir a pantalla de inicio o Instalar aplicación. iPhone Safari: Compartir > Añadir a pantalla de inicio. Los nombres pueden variar.

## 5. Campo y conectividad

Abre el sitio con buena conexión antes de salir, espera que se cargue y prueba sin conexión. El service worker guarda la interfaz, JSON y Leaflet si la CDN responde; no descarga teselas cartográficas ni garantiza último mapa visible. El navegador puede conservar algunas teselas en su caché HTTP; no se garantiza. No se realiza precarga masiva de mapas de OSM. Puedes navegar por la lista y copiar coordenadas aun si el fondo no aparece. En Google Maps descarga previamente un mapa sin conexión de la zona. GPS puede funcionar sin datos móviles, pero la precisión y las rutas dependen del equipo, cobertura cartográfica y disponibilidad. Las rutas rurales pueden acabar en un camino cercano y no en la entrada. El mapa satelital requiere internet y está sujeto a condiciones del proveedor. Los enlaces Google Maps no necesitan API key; APIs comerciales de rutas, geocodificación o mapas incrustados pueden exigir clave, cuenta de facturación y tener costos. El acceso a servicios de mapas de terceros está sujeto a sus términos y disponibilidad.

## 6. Visitas

Pulsa Marcar visitado en la ficha; puedes revertirlo. Se conserva en localStorage del navegador, no se sincroniza entre dispositivos. Exportar visitas genera JSON para respaldo (la versión actual no reimporta ese archivo). Orden por distancia es en línea recta, no ruta por carretera. Los puntos coincidentes se agrupan sin alterar coordenadas; el popup muestra todas las fichas y la lista mantiene un elemento por predio.

## 7. Archivos

index.html interfaz; css/styles.css estilos; js/app.js mapa y controles; data/predios.json datos; data/validacion.json informe; scripts/excel_a_json.py conversor; manifest.webmanifest y sw.js PWA; icons/ iconos; requirements.txt dependencia Python.

Pruebas realizadas: conversión del Excel original y comprobación de sintaxis JavaScript. No se ha probado en un teléfono real ni publicado en GitHub. Comprueba mapa, enlaces, ubicación, filtros y caché después de publicar. Para futuras versiones: sincronización con autenticación, importación de respaldo, rutas multiparada y optimización vial, delimitación municipal mediante cartografía oficial.
