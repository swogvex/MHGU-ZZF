<div align="center">

# Desinstalar

[English](UNINSTALL.md) · **Español**

</div>

**No hay que vender ni borrar nada.** Tus armas, armaduras y materiales de ZZF se quedan en la partida y vuelven si instalas ZZF otra vez.

| | Cómo |
|---|---|
| **Windows** | Cierra el juego y abre **`UNINSTALL-ZZF.bat`**, junto a `mhgurecomp.exe` |
| **Android** | Cierra el juego. En la app de ZZF: **Opciones y ayuda > Quitar ZZF** |

- **¿ZZF 0.7.0 o anterior?** No trae desinstalador: [actualiza](INSTALL.es.md) antes y después desinstala.
- **Deja la carpeta pequeña `MHGU-ZZF` en `mods`.** Tiene un solo archivo, y con él el juego abre una partida que lleve equipo de ZZF.
- **No vendas lo que el baúl muestre como no disponible:** es tu equipo de ZZF.
- En Windows, lo que se quita queda en `zzf-backups\<fecha-hora>`. Bórralo cuando quieras.

> [!CAUTION]
> Nunca borres a mano la carpeta de ZZF: con equipo de ZZF en la partida, **el juego se cierra o el cazador no carga**. ¿Te ha pasado? Instala ZZF otra vez y el cazador vuelve.

## Quitarlo del todo

Para seguir sin esa carpeta pequeña, o para volver a [Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition#install), necesitas una partida de **antes** de ZZF:

1. Cierra el juego y quita ZZF como arriba.
2. Borra `MHGU-ZZF` de `mods` y su línea de `mods\load_order.txt`.
3. Vuelve a poner tus `system` y `system_backup` antiguos en la carpeta de partidas, y saca de ella todos los archivos `mhgu-sdk-*`. Lo que hiciste después de esa copia se pierde.

La ZZF 0.1.0 no añadía equipo: basta con borrar su carpeta `MHGU-DE-ZZF`.
