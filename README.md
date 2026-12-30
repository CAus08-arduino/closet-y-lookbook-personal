# closet-y-lookbook-personal

"Mi clóset": app web para elegir qué ponerte. Tiene 33 prendas y 44 outfits ordenados por plan (cena, cita, comida familiar, café, paseo, viaje, concierto y fiesta). Todo vive en un solo archivo, `index.html`: ábrelo en el navegador y listo.

- **Lookbook:** eliges a dónde vas y deslizas cartas hasta encontrar tu look.
- **Armar look:** combinas prendas, con o sin gorra, y la app te dice si queda Excelente, Buena o Evitar.
- **Mi clóset:** tus prendas en el perchero. Puedes agregar más con foto.

Los favoritos, usos y prendas nuevas se guardan en el navegador de cada dispositivo. Reconocer una prenda solo con la foto funciona dentro de Claude; en cualquier otro lugar se llenan los datos a mano.

## Cambiar la app

No edites `index.html`: se genera con lo que hay en `src/`.

| Carpeta | Qué tiene |
|---|---|
| `src/nuevo.html` | Pantallas, outfits y comportamiento |
| `src/v2.html` | Prendas, reglas de combinación y alta con foto. `arma.py` toma solo esas partes |
| `src/src.css` | Estilos |
| `src/prendas`, `src/escenas` | Imágenes |
| `pruebas/` | Pruebas en navegador |
| `imagenes/` | Scripts con los que se hicieron las imágenes. Necesitan las fotos originales, que no están aquí |

```sh
npm install
npm run build
npm test
```

Hace falta Python 3 para armarla y Playwright con Chromium para las pruebas. `pruebas/ia.js` y `pruebas/cor.js` necesitan además fotos propias en `fotos/`, o en la carpeta que indique la variable `FOTOS`.
