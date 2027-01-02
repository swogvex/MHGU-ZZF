<div align="center">

# Compatibilidad

[English](COMPATIBILITY.md) · **Español**

</div>

ZZF añade al juego y nunca sustituye un archivo del juego base. Va por su cuenta: no usa Definitive Edition y no es compatible con ella. Los choques vienen de dos mods que ocupan el mismo hueco libre: el mismo ID, fila de tabla, carpeta de escenario, fila de menú o bytes de código. Esta página dice qué necesita ZZF y qué deja libre.

## Versiones probadas

| Pieza | Versión | Estado |
|---|---|:-:|
| MHGU | 1.4.0, build `FB08F1D20FD1204FE7070672777F869B` | ![obligatorio](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| MHGU Recomp | 0.24.2 (también, una caza entera en la 0.25.6) | ![probado](https://img.shields.io/badge/-test%20bench-f5b93a?style=flat-square) |
| Archivos del jugador | los 1568 archivos que ZZF no puede incluir ([INSTALL.es.md](INSTALL.es.md), apartado 2); SHA-256 en [`player-files.sha256`](installer/player-files.sha256) | ![obligatorio](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| GU Native (khorne), Android | 1.2.1, con la app de ZZF 1.1.0 | ![probado](https://img.shields.io/badge/-simulated%20phone-f5b93a?style=flat-square) |
| SDK de MHGU | mhgu-mods `bb7437a` con los cambios de ZZF (`sdk/zzf.patch`), en el zip de ZZF | ![obligatorio](https://img.shields.io/badge/-required-c0392b?style=flat-square) |
| Magnet Spike + Tonfa (403JT) | ninguna | ![no compatible](https://img.shields.io/badge/-not%20compatible-555?style=flat-square) |
| MHGU Definitive Edition | ninguna | ![no compatible](https://img.shields.io/badge/-not%20compatible-555?style=flat-square) |

ZZF se queda en estas versiones a propósito: solo pasa a una nueva después de probarla. En `log.txt`, busca:

- `zzf: <versión> on`: ZZF está funcionando.
- `zzf: title: ZZF's picture ready`: la pantalla de Pulsa A mostrará el título de ZZF. Si una línea `zzf: title:` dice que sale el título del juego, otro mod (o un cambio de Recomp) se cruzó: ZZF sigue funcionando, con el título del juego. Infórmanos con tu `log.txt`.

**Nunca junto a ZZF:** Definitive Edition, el Magnet Spike + Tonfa de 403JT u otra copia de los plugins de mhgu-mods. Cambian el mismo código del juego. El instalador rechaza la primera y retira el segundo.

**En línea.** Todos los jugadores de una sala necesitan las mismas versiones de Recomp y ZZF y los mismos archivos del jugador. Los mapas y las cacerías nuevos desde la 0.6.0 aún no se han jugado en línea: cualquier informe ayuda.

**Vida de los monstruos.** Está ajustada para el valor normal de MHGU Recomp, `HubHP = 1.5` (`[Village Quests]` en `mhgurecomp.ini`), que también afecta a Puños de fuego, El león que se tragó el sol, las tres misiones de Howling Zinogre solo, las tres de Doragyurosu y las tres de Varusaburosu. La forja bajo las nubes, las cacerías de dos o tres monstruos y las de Inagami, Hyujikiki, Toa Tesukatora, Keoaruboru, los tres Espinas, Elzelion, Disufiroa, Shen Gaoren, Yama Tsukami y Zerureusu no dependen de él. Con otro valor, el monstruo tendrá más o menos vida de la prevista; en una sala cuenta el valor del anfitrión.

**Idioma.** Los nombres, descripciones, listas de controles y avisos de caza de las armas y estilos de ZZF están en todos los idiomas que tiene MHGU, y siguen siempre el idioma de la partida ([INSTALL.es.md](INSTALL.es.md)). El francés, alemán, italiano y chino aún no los ha revisado nadie que los hable como lengua materna. Las líneas de ZZF en `log.txt` siempre salen en inglés.

## Qué añade ZZF, y sus números

| Qué | Números |
|---|---|
| Magnet Spike | tipo de arma 16, armas 4097 y 4098, y las propias de ZZF entre 50300 y 50399 |
| Tonfa | tipo de arma 17, armas 4353 y 4354, y las propias de ZZF entre 50000 y 50299 |
| Accel Axe | tipo de arma 18, armas 4609 a 4611 y 4865 a 4867 |
| Equipo de Voljang | armas 13530, 24735, 24741, 24750 y 24756, y la Accel Axe propia de ZZF, 50400; armaduras 11877 y 11878 |
| Equipo de Doragyurosu | armas 10921, 10922, 10942, 10943, 10956, 10959, 14855, 14858, 14887, 14890, 14914, 14917, 14997, 15000, 15035, 15038, 15054, 15057, 15090, 15093, 24300, 24690, 50404 y 50405, y la Accel Axe propia de ZZF, 50402; armaduras 10634, 10635, 12117 y 12118 |
| Equipo de Varusaburosu | armas 12922, 12927, 22813, 22818, 22823, 22828 y 25072, y la Accel Axe propia de ZZF, 50403; armaduras 11656 y 11657 |
| Equipo de Zinogre | Tonfa 50170 y la Accel Axe propia de ZZF, 50401 |
| Equipo de Inagami | armas 13916, 13920, 15225, 15226, 15227, 15228, 15229, 15230, 15231, 15232, 15233, 15234, 15235, 15236, 26104, 26108, 26112 y 26960, y la Accel Axe propia de ZZF, 50406; armaduras 11550, 11551, 11637 y 11638 |
| Equipo de Hyujikiki | armas 13784, 13788, 15219, 15220, 15221, 15222, 15223, 15224, 25606 y 26944, y la Accel Axe propia de ZZF, 50407; armaduras 11185 y 11186 |
| Equipo de Toa Tesukatora | armas 15245, 15246, 15247 y 15248, y la Accel Axe propia de ZZF, 50408; armaduras 11875 y 11876 |
| Equipo de Keoaruboru | armas 15249, 15250, 15251 y 15252, y la Accel Axe propia de ZZF, 50409; armaduras 11942 y 11943 |
| Equipo de Espinas | armas 10188, 10191, 10194, 10852, 10855, 10858, 10861, 10864, 10867, 10870, 10873, 41501, 41502, 41503, 41504, 41505, 41506, 41507, 41508, 41509, 41510, 41511, 41512, 41513, 41514 y 50410, y la Accel Axe propia de ZZF, 50413; armaduras 10403, 10404, 10405, 10406, 10407, 10408, 41601, 41602, 41603, 41604 y 41605 |
| Equipo de Espinas naranja | armas 10241, 10248, 10975, 10987, 10998, 11006, 11043, 11050, 11058, 11066, 41515, 41516, 41517, 41518, 41519, 41520, 41521, 41522, 41523, 41524, 41525, 41526, 41527, 41528, 41529 y 50411, y la Accel Axe propia de ZZF, 50414; armaduras 41606, 41607, 41608, 41609 y 41610 |
| Equipo de Espinas blanco | armas 10758, 10760, 10762, 14085, 14088, 14091, 14094, 14097, 14100, 14103, 14106, 41530, 41531, 41532, 41533, 41534, 41535, 41536, 41537, 41538, 41539, 41540, 41541, 41542, 41543 y 50412, y la Accel Axe propia de ZZF, 50415; armaduras 41611, 41612, 41613, 41614 y 41615 |
| Equipo de Elzelion | armas 13859, 25872, 25873, 25874, 25875 y 25876, y la Accel Axe propia de ZZF, 50417; armaduras 22084 y 22087 |
| Equipo de Disufiroa | armas 11905, 19021, 19046, 19072, 21599 y 22840, y la Accel Axe propia de ZZF, 50416; armaduras 14227 y 14230 |
| Equipo de Shen Gaoren | armas 10101, 10316, 10720, 10877, 11018, 14109, 14113, 14394, 15899 y 16783, y la Accel Axe propia de ZZF, 50418; armaduras 10216 y 10217 |
| Equipo de Yama Tsukami | armas 10049, 10088, 10138, 10317, 10828, 14519, 14565, 14859, 15351, 15817 y 16423, y la Accel Axe propia de ZZF, 50419; armaduras 10220 y 10221 |
| Equipo de Zerureusu | armas 12092, 12097, 12102, 19685, 19686, 19687, 19688, 19689, 19690, 19691, 19708 y 21602, y la Accel Axe propia de ZZF, 50420; armaduras 14860 y 14865 |
| Mapas | 70 (Ruinas antiguas), 71 (Ruinas del fuerte), 72 (arena volcánica), 73 (Cima del bosque), 74 (Gran bosque), 75 (Torre antigua), 76 (Fin del mundo), 77 (Bosque de bambú), 78 (Tierras altas), 79 (Mar polar), 80 (Base de intercepción), 81 (cima de la Torre antigua), 82 (el Fuerte) y 83 (la Torre antigua entera) |
| Misiones | 11000001 a 11000003, 11000007 a 11000009 y 11000011 a 11000015, y las propias de ZZF, 11020011, 11020013 y 11020016 a 11020043, 11020045, 11020046 y 11020048 a 11020050; y 11021101, 11021102, 11021736, 11023318, 11025485, 11025884 y 11026043 |
| Estilos Extreme | estilos 10 a 15: gran espada, espadas dobles, espada larga, hacha espada, espada y escudo, lanza pistola |

Salvo las armas, los mapas y las misiones propios de ZZF y el equipo de los monstruos, son los números de mhgu-mods, así que en ellos sus partidas y las de ZZF coinciden. mhgu-mods solo no conoce el equipo propio de ZZF: no juegues sin ZZF una partida que lo tenga. Las armas y los objetos se guardan en la carpeta de partidas en `mhgu-sdk-<hueco>.json`, junto a la partida del juego; las armaduras van en la propia partida del juego, así que quita ZZF con su [desinstalador](UNINSTALL.es.md).

## Sin probar

**Android:** la app de ZZF está probada en un móvil simulado, con GU Native, el de khorne. Las cacerías de cada versión solo se prueban en Windows. Pasos: [INSTALL.es.md](INSTALL.es.md#android).

Emuladores, una Switch real y mods distintos de los de arriba. Los informes son bienvenidos: [abre una incidencia](https://github.com/swogvex/MHGU-ZZF/issues/new?template=bug_report.yml) con tu lista completa de mods y tu `log.txt`.
