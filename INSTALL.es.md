<div align="center">

# Instalar

[English](INSTALL.md) · **Español**

</div>

> [!NOTE]
> Esta guía es para ZZF desde la 0.5.0, que va por su cuenta: **no** usa Definitive Edition. ¿Sigues en la 0.1.0? Tiene [su propia guía](https://github.com/swogvex/MHGU-ZZF/blob/v0.1.0/INSTALL.md) (solo en inglés).

```mermaid
flowchart LR
  A["Tu MHGU 1.4.0"] --> B["1 · MHGU Recomp"] --> C["2 · Tus archivos"] --> D["3 · ZZF"]
  classDef next fill:#0b3a5c,stroke:#58a6ff,color:#fff
  class D next
```

## Antes de empezar

Estos son los pasos para Windows. En un móvil o una tableta, ve a [Android](#android).

- [ ] Windows 10 u 11 de 64 bits, con una tarjeta gráfica compatible con Vulkan 1.2.
- [ ] Tu **propia** copia de Monster Hunter Generations Ultimate con la actualización **1.4.0**.
- [ ] Una copia de toda tu carpeta `save_0` ([dónde está](#usar-otra-partida)), fuera de las carpetas del juego.
- [ ] **Sin Definitive Edition.** Nunca funcionan juntos: usa uno u otro.

## 1. MHGU Recomp

1. Descarga la versión que indica [COMPATIBILITY.es.md](COMPATIBILITY.es.md) desde [MHGU Recomp](https://github.com/morerokk/MHGURecomp/releases) y extráela en la carpeta que quieras.
2. Extrae `exefs` y `romfs` de **tu** juego con la actualización 1.4.0 aplicada (el README de Recomp lo explica; en Ryujinx: clic derecho en el juego, *Extract Data*).
3. Ponlos en la carpeta `data` de Recomp: `data\exefs\main` y `data\romfs\nativeNX\…` (unos 35.500 archivos, 12,3 GB).
4. Abre `mhgurecomp.exe` una vez. Si llega a la pantalla de título, la base funciona.

**El DLC gratuito va incluido.** La descarga de Recomp trae las misiones de evento y los desafíos, los lotes de objetos y los felynes en su carpeta `bonus`, y los copia en la partida a partir del segundo arranque, si la partida aún no los tiene. No hay que añadir nada: basta con no borrar esa carpeta y dejar `BonusContent = On`.

<details>
<summary><b>Consejo: controla las actualizaciones</b></summary>

En `mhgurecomp.ini`, `Updates = Off` detiene las actualizaciones automáticas. [COMPATIBILITY.es.md](COMPATIBILITY.es.md) dice con qué versión de Recomp se probó ZZF.
</details>

<details>
<summary><b>Cambiar el idioma</b></summary>

En el menú principal del juego: *Opciones*, *Selección de idioma*. MHGU tiene inglés, francés, español, alemán, italiano y chino tradicional y simplificado; los textos de ZZF siguen siempre al del juego.

Si un idioma muestra textos que no son suyos (portugués al elegir *English*, por ejemplo), la copia del juego lleva una traducción de aficionados que lo sustituyó. ZZF nunca cambia los textos del juego: extrae `romfs` otra vez de una copia sin modificar.
</details>

## 2. Tus archivos del jugador

Las armas, los estilos y los monstruos de ZZF necesitan archivos que son de Capcom o de otros autores, así que **el zip de ZZF no los incluye**. Van en una carpeta llamada `player-files`.

Hay dos formas de conseguirlos:

- **Hacerlos** con unas cuantas herramientas, a partir de tu propio juego y de los mods de los que salen: [paso a paso](#hacer-los-archivos-del-jugador-uno-mismo).
- **Encontrarlos en la página de archivos**, para quien le dé pereza, o no los encuentre o no pueda hacerlos: [ZZF Hunting Legacy](https://zzf-hunting-legacy.vercel.app/). La contraseña está en el [Discord de ZZF](https://discord.gg/Gqjgq5bZWg).

Después:

1. Extrae el zip de ZZF entero en una carpeta nueva, no dentro de `mods\`.
2. Pon la carpeta `player-files` junto a `INSTALL-ZZF.bat`. Dentro solo hay una carpeta `romfs`.

Solo los necesitas una vez: las actualizaciones aprovechan los que ya están instalados, y las notas de cada versión avisan si hacen falta archivos nuevos.

### Hacer los archivos del jugador uno mismo

[`player-files.sha256`](installer/player-files.sha256) tiene la lista de archivos con su ruta. Necesitas [Python](https://www.python.org/downloads/) 3.12 o posterior y este repositorio (*Code*, *Download ZIP*); ejecuta los comandos en su carpeta `tools`.

- **Tipos de arma, estilos Extreme, Voljang, Howling Zinogre, Doragyurosu y Varusaburosu:** los plugins y archivos de [mhgu-mods](https://github.com/super-wzk/mhgu-mods), commit `bb7437a` (su `docs/build.md`, en chino, explica cómo se hacen). Varusaburosu necesita además unos cambios que ZZF todavía no ha publicado: hechos solo con ese commit, sus archivos no pasan la comprobación. Su plugin y su archivo llevan también los arreglos de los commits `66af23a4` y `ffc72e55`. El plugin de la espada larga Extreme es el commit `bc994a0` con el cambio de `battle.rs` del commit `f639ad86`.
- **Textos, recompensas, vida y ataque en rango G de Voljang, las piezas finas de Voljang y Howling Zinogre por los dos lados, y los sonidos de Voljang, Howling Zinogre y Doragyurosu sonando a la vez:** `python prepare_voljang.py <carpeta nativeNX de mhgu-mods> <carpeta nativeNX de player-files>`.
- **Entradas de Voljang y Doragyurosu:** `python add_entrances.py <carpeta nativeNX de mhgu-mods> <carpeta nativeNX de player-files>`.
- **Aura de Doragyurosu despierto**, que sin esto se ve como placas negras: necesita `python -m pip install numpy==2.5.5` y va después de `prepare_voljang.py`, sobre el archivo que ese deja en player-files: `python fix_aura.py <carpeta nativeNX de player-files>/arc/enemy/em110_09.arc <el mismo archivo>`.
- **Modelos de Tonfas y Magnet Spikes:** el [Magnet Spike + Tonfa](https://github.com/403JT/MHGURecomp-Magnet-Spike) v0.5.2 de 403JT. Ejecuta `python fix_weapon_models.py <carpeta de 403JT> <carpeta de player-files>` una vez con `arc\weapon\tf01` y otra con `arc\weapon\w05`.
- **Misiones:** ese mismo comando crea también las misiones propias de Howling Zinogre, Doragyurosu y Varusaburosu, las cacerías con varios monstruos y la de la arena volcánica.
- **Los catorce mapas de Frontier, Volja Kaldera, Rayo aullante, Segadora del Trueno Oscuro, Grilletes de Brasa, Abanico del Sueño, Cola Erizada, Glaciar Partido, Cumbre Despierta, Rosen Dorn, Kaktus Dorn, Perle Dorn, Cuernos del Cero, Pira Helada, Bastión de Brasa y Llamada de la Montaña:** extrae el zip de ZZF y haz doble clic en `MAKE-PLAYER-FILES.bat`. Te pide la carpeta de MHGU Recomp y la de Monster Hunter Frontier (la que tiene `dat`, o `Client` dentro), solo las lee y deja los archivos, ya comprobados, en `player-files`. Los mapas necesitan tu propio cliente de Frontier; las quince Accel Axe no: pulsa Intro sin escribir ninguna carpeta para crear solo las hachas. ¿Vas a actualizar con `UPDATE-ZZF.bat`? Copia antes esa carpeta `player-files` junto a `mhgurecomp.exe`.
- **Inagami, Hyujikiki, Toa Tesukatora y Keoaruboru, los tres Espinas y Disufiroa:** parten de tres paquetes de archivos ya convertidos que no son de ZZF y que ZZF no puede publicar, uno para los cuatro primeros, otro para los Espinas y otro para Disufiroa. Con cada paquete, copia a player-files sus archivos que estén en la lista, ejecuta `python prepare_four.py <carpeta nativeNX del paquete> <carpeta nativeNX de player-files> <carpeta nueva>`, que crea sus misiones, textos y recompensas, y copia la carpeta nueva encima de player-files. El paquete de Disufiroa crea también las misiones de Elzelion y arregla los sonidos de los dos: ten antes `arc/enemy/em166_00.arc` en player-files, y necesita un paso más para el Fin del mundo, cuando `MAKE-PLAYER-FILES.bat` ya ha creado los mapas: `python prepare_disufiroa.py <carpeta nativeNX del paquete> <carpeta nativeNX de player-files> <carpeta nueva>`, que también se copia encima de player-files. Los demás archivos propios de Elzelion no tienen una herramienta así, y los de Shen Gaoren y Yama Tsukami tampoco, salvo sus mapas y sus Accel Axe: su código está en `sdk/zzf.patch`. Sin todo esto, usa la página de archivos.
- **Equipo de los monstruos:** tus propios modelos, convertidos en archivos del juego con el [conversor de modelos](converter/README.md#conversor-de-modelos-de-zzf) de ZZF.

## 3. ZZF

Cierra el juego. Haz doble clic en `INSTALL-ZZF.bat` y, cuando lo pida, pega la carpeta de MHGU Recomp (la que tiene `mhgurecomp.exe`). El instalador:

- comprueba que no falta ningún archivo del jugador, y nombra los que no son de la versión probada con ZZF;
- pone ZZF y tus archivos en `mods\MHGU-ZZF`, una sola carpeta, y la deja como última línea de `mods\load_order.txt`, con los demás mods en su orden;
- retira el mod `Magnet-Spike` de 403JT, preguntando antes: añade las mismas armas de otra manera, así que no pueden funcionar juntos. **Antes de decir que sí**, con ese mod todavía puesto, equípate un arma del juego base, borra los sets que usen sus armas, vende esas armas, guarda y copia tu partida;
- guarda lo que sustituye en `zzf-backups\<fecha-hora>`, junto a `mhgurecomp.exe`; puedes borrarlo cuando el juego funcione;
- se para sin cambiar nada si el juego está abierto, si Definitive Edition está instalado o si falta un archivo del jugador, y lo deja todo como estaba si un paso falla a medias.

Para jugar, abre `mhgurecomp.exe`. Para comprobar que ZZF está activo, cierra el juego y abre `log.txt`. Busca esta línea:

```text
[forge] [INFO] zzf: <versión> on
```

Si no hay ninguna línea `zzf:`, ZZF no se cargó: revisa el nombre de la carpeta y su línea en `load_order.txt`.

## Si vienes de Definitive Edition

1. Haz una copia de seguridad de tu partida.
2. Quítate la armadura y las armas de Definitive Edition antes de quitarla: [su README](https://github.com/Scrimas/MHGU-Definitive-Edition#install) avisa de que, si no, el juego se cierra.
3. Quita la carpeta `MHGU Definitive Edition` y su línea de `load_order.txt`, y la carpeta antigua `MHGU-DE-ZZF` si tenías ZZF 0.1.0.
4. Instala ZZF como arriba. Los monstruos, objetos y equipo de Definitive Edition no forman parte de ZZF.

## Actualizar

Cierra el juego y haz doble clic en `UPDATE-ZZF.bat`, que el instalador deja junto a `mhgurecomp.exe`. Descarga solo la versión nueva de ZZF, la comprueba y la instala. Tu partida, el juego y tus archivos del jugador se quedan como están, y la versión anterior se guarda en `zzf-backups`. ¿Habías añadido modelos propios a `MHGU-ZZF`? Vuelve a copiarlos desde ahí.

Lee antes las notas de la versión: dicen si necesita otro Recomp o archivos del jugador nuevos. Los archivos nuevos van en una carpeta `player-files` junto a `mhgurecomp.exe`; si faltan o son antiguos, el actualizador se detiene, te dice cuáles son y no cambia nada. Si haces tú los archivos del jugador, deja ahí tus copias en cada actualización.

> [!IMPORTANT]
> - **Desde la 0.7.0 o anterior: necesitas los archivos del jugador nuevos** (ocho mapas más, nueve monstruos, sus misiones y su equipo, y algunos archivos cambiados). Pon primero la carpeta `player-files` nueva y después abre `UPDATE-ZZF.bat`.
> - **Desde la 0.6.0 o anterior**, actualiza también MHGU Recomp a la versión de [COMPATIBILITY.es.md](COMPATIBILITY.es.md): lo hace `mhgurecomp-updater.exe`, que conserva tus carpetas `mods` y `data`. Si en `mhgurecomp.ini` pone `Updates = Off`, cámbialo antes a `Ask`: con `Off` solo abre el juego.

**¿Se cortó una actualización a medias?** (un apagón, la ventana cerrada) No abras el juego todavía: actualiza antes a mano, como se explica abajo.

También puedes actualizar a mano: extrae el zip nuevo en una carpeta nueva y abre su `INSTALL-ZZF.bat`.

## Android

ZZF se hace y se prueba en Windows, pero también hay jugadores que lo usan en Android, con una aplicación de MHGU Recomp. Ahí los `.bat` no funcionan: la carpeta de ZZF se pone a mano.

**Antes de empezar:** el juego ya tiene que abrirse en tu móvil o tableta sin ZZF. Sigue la guía de la aplicación que uses, como [la de MHGU Recomp](https://github.com/morerokk/MHGURecomp#android) (en inglés).

### 1. Consigue la carpeta `MHGU-ZZF` completa

Lleva ZZF **y** los archivos del jugador: 423 archivos en la 0.7.0, unos 190 MB. Hay dos formas:

- **Hacerla en un PC con Windows:** instala o actualiza ZZF ahí, como arriba. El instalador comprueba todos los archivos y deja la carpeta lista en `mods\MHGU-ZZF`, dentro de tu carpeta de MHGU Recomp.
- **Descargarla ya hecha:** la descarga completa de la [página de archivos](#2-tus-archivos-del-jugador) ya la trae, en `Game/mods/MHGU-ZZF`.

No montes la carpeta a mano con el zip de ZZF y `player-files`: el instalador también ajusta la Accel Axe, y sin ese paso la tuya funcionaría distinta a la de los demás.

### 2. Busca la carpeta `mods`

Depende de dónde guarde el juego tu aplicación. Son ejemplos; las tuyas pueden llamarse de otra forma:

| Dónde está el juego | Dónde va ZZF |
|---|---|
| En una carpeta tuya | `Almacenamiento interno/MHGU/mods/MHGU-ZZF` |
| En una carpeta de la tarjeta SD | `Tarjeta SD/MHGU/mods/MHGU-ZZF` |
| En la carpeta de la aplicación | `Almacenamiento interno/Android/data/<nombre de la aplicación>/files/mods/MHGU-ZZF` |

En una carpeta tuya, `mods` está junto a `exefs` y `romfs`. Si no existe, créala, en minúsculas. Bien puesta, queda así:

```text
MHGU/
├─ exefs/
├─ romfs/                  el juego: nunca copies ZZF aquí
└─ mods/
   └─ MHGU-ZZF/
      ├─ version.txt
      └─ romfs/
         └─ nativeNX/
```

En las versiones recientes de Android, el gestor de archivos del móvil no puede abrir `Android/data`. Conecta el móvil a un PC con un cable USB y elige *Transferencia de archivos*, o usa el botón de la propia aplicación para importar un mod, si lo tiene.

### 3. Instala

1. Cierra el juego del todo y copia tu carpeta de partida entera en un sitio seguro. Es la que se llama `save_0`, o la que tiene el archivo `system`; la guía de la aplicación dice dónde está.
2. ¿Tienes Definitive Edition o el Magnet Spike + Tonfa de 403JT? Nunca funcionan junto a ZZF. Con ellos todavía puestos, equípate un arma y una armadura del juego base, borra los sets que usen su equipo, vende sus armas y guarda. Después, sácalos de `mods`.
3. Copia `MHGU-ZZF` dentro de `mods` y espera a que termine la copia.
4. Si en `mods` hay un `load_order.txt`, tiene que llevar una línea que diga `MHGU-ZZF`. Si tu aplicación tiene una página de mods, comprueba que ZZF esté activado.
5. Abre el juego. Si la pantalla de título muestra el logo de ZZF, funciona.

### Actualizar en Android

1. Lee las notas de la versión y consigue la carpeta `MHGU-ZZF` nueva y completa, como en el paso 1.
2. Cierra el juego del todo y copia tu carpeta de partida entera en un sitio seguro.
3. Borra la `MHGU-ZZF` antigua de `mods` y copia la nueva en su lugar. Reemplazar los archivos también sirve, pero deja dentro lo que la versión nueva haya retirado.
4. Abre el juego.

> [!WARNING]
> - **No abras el juego entre borrar la carpeta antigua y copiar la nueva:** sin ZZF, un cazador que lleve su equipo hace que el juego se cierre, o no carga.
> - **No dejes la copia antigua dentro de `mods`,** ni con otro nombre: el juego podría cargar las dos.
> - **El equipo de ZZF está en los archivos `mhgu-sdk-*` de la carpeta de partida,** junto a `system` y `system_backup`. El botón de una aplicación para exportar o importar la partida puede dejarlos fuera: copia la carpeta entera.

Algunas aplicaciones de Android no traen el DLC gratuito del juego; su guía dice cómo añadirlo. Si algo falla, pide ayuda con el `log.txt` de la aplicación y di qué aplicación y qué móvil usas.

## Usar otra partida

MHGU guarda la partida en `save_0`, normalmente en `%APPDATA%\MHGURecomp\save\save_0` (pega esa ruta en la barra de direcciones del Explorador). Para usar otra:

1. Cierra el juego y copia la carpeta `save_0` entera en un sitio seguro. Las copias automáticas de Recomp solo guardan `system` y `system_backup`, no los archivos de ZZF.
2. Pon en `save_0` los dos archivos de la otra partida, `system` y `system_backup`. Los dos tienen que ser de la misma partida, de MHGU 1.4.0 de Switch o de Recomp.
3. Saca de `save_0` todos los archivos `mhgu-sdk-*`: son de la partida que has sustituido. Si la otra partida se jugó con ZZF, pon ahí sus propios archivos `mhgu-sdk-*`.

## ¿Algo ha ido mal?

Mira [SUPPORT.md](SUPPORT.md). Incluye tu `log.txt` cuando informes de un problema.
