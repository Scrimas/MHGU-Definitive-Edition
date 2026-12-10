<h1 align="center" style="text-align: center"><img src=".github/banner.png" width="640" alt="MHGU Definitive Edition"></h1>
<p align="center" style="text-align: center"><b>Monster Hunter 4 Ultimate monsters in Monster Hunter Generations Ultimate (Switch, v1.4)</b></p>
<p align="center" style="text-align: center"><a href="#monsters"><img src=".github/icons/Gogmazios.png" width="72" alt="Gogmazios" title="Gogmazios"></a> <a href="#monsters"><img src=".github/icons/Dalamadur.png" width="72" alt="Dalamadur" title="Dalamadur"></a> <a href="#monsters"><img src=".github/icons/Dalamadur_Tail.png" width="72" alt="Dalamadur (tail)" title="Dalamadur (tail)"></a> <a href="#monsters"><img src=".github/icons/Shah_Dalamadur.png" width="72" alt="Shah Dalamadur" title="Shah Dalamadur"></a> <a href="#monsters"><img src=".github/icons/Shah_Dalamadur_Tail.png" width="72" alt="Shah Dalamadur (tail)" title="Shah Dalamadur (tail)"></a> <a href="#monsters"><img src=".github/icons/Tigerstripe_Zamtrios.png" width="72" alt="Tigerstripe Zamtrios" title="Tigerstripe Zamtrios"></a> <a href="#monsters"><img src=".github/icons/Stygian_Zinogre.png" width="72" alt="Stygian Zinogre" title="Stygian Zinogre"></a> <a href="#monsters"><img src=".github/icons/Black_Gravios.png" width="72" alt="Black Gravios" title="Black Gravios"></a> <a href="#monsters"><img src=".github/icons/Monoblos.png" width="72" alt="Monoblos" title="Monoblos"></a> <a href="#monsters"><img src=".github/icons/Tidal_Najarala.png" width="72" alt="Tidal Najarala" title="Tidal Najarala"></a> <a href="#monsters"><img src=".github/icons/Shrouded_Nerscylla.png" width="72" alt="Shrouded Nerscylla" title="Shrouded Nerscylla"></a> <a href="#monsters"><img src=".github/icons/Desert_Seltas_Queen.png" width="72" alt="Desert Seltas Queen" title="Desert Seltas Queen"></a> <a href="#monsters"><img src=".github/icons/Desert_Seltas.png" width="72" alt="Desert Seltas" title="Desert Seltas"></a> <a href="#monsters"><img src=".github/icons/Crimson_Fatalis.png" width="72" alt="Crimson Fatalis (4U)" title="Crimson Fatalis (4U)"></a> <a href="#monsters"><img src=".github/icons/Black_Diablos.png" width="72" alt="Black Diablos" title="Black Diablos"></a> <a href="#monsters"><img src=".github/icons/Blue_Yian_Kut-Ku.png" width="72" alt="Blue Yian Kut-Ku" title="Blue Yian Kut-Ku"></a> <a href="#monsters"><img src=".github/icons/Red_Khezu.png" width="72" alt="Red Khezu" title="Red Khezu"></a> <a href="#monsters"><img src=".github/icons/Purple_Gypceros.png" width="72" alt="Purple Gypceros" title="Purple Gypceros"></a> <a href="#monsters"><img src=".github/icons/Pink_Rathian.png" width="72" alt="Pink Rathian" title="Pink Rathian"></a> <a href="#monsters"><img src=".github/icons/Azure_Rathalos.png" width="72" alt="Azure Rathalos" title="Azure Rathalos"></a> <a href="#monsters"><img src=".github/icons/Frenzy.png" width="72" alt="Frenzied monsters" title="Frenzied monsters"></a> <a href="#monsters"><img src=".github/icons/Apex.png" width="72" alt="Apex monsters" title="Apex monsters"></a></p>
<p align="center" style="text-align: center"><a href="../../releases/latest"><img src="https://img.shields.io/github/v/release/Scrimas/MHGU-Definitive-Edition?label=release" alt="Release"></a> <a href="../../releases"><img src="https://img.shields.io/github/downloads/Scrimas/MHGU-Definitive-Edition/total" alt="Downloads"></a> <a href="https://discord.gg/9J4H4x8Fzc"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fdiscord.com%2Fapi%2Fv10%2Finvites%2F9J4H4x8Fzc&query=%24.guild.name&label=Discord&logo=discord&logoColor=white&color=5865f2" alt="Discord"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue" alt="License: GPL-3.0-or-later"></a> <img src="https://img.shields.io/badge/MHGU-Switch%20v1.4-c0392b" alt="MHGU v1.4"> <img src="https://img.shields.io/badge/runs%20on-Ryujinx%20%7C%20yuzu%20%7C%20Eden%20%7C%20MHGU%20PC%20Recomp%20%7C%20Switch-555" alt="Runs on Ryujinx, yuzu, Eden, MHGU PC Recomp, Switch"></p>

Missed Gogmazios in Generations Ultimate? So did I. This mod brings a lot of MH4U's monsters over, and not as reskins: each
one fights with its own MH4U moves, traced in MH4U's code, and brings its arena, music, quests, gear and Hunter's
Notes along. Everything is added, nothing is replaced: your save and every MHGU monster stay right where you left
them.

## Install

**The easy way:** grab the *MHGU Definitive Edition Installer* from the [latest release](../../releases/latest)
(`.exe` for Windows, `.AppImage` for Linux; `x86_64` for a PC, `arm64` for ARM such as Windows on Snapdragon or a
Linux handheld) and run it. Tick where the mod goes (Ryujinx, yuzu / Eden and their forks, MHGU PC Recomp, an
Atmosphère SD card, any folder) and it does the rest: downloads the mod, keeps it updated, removes it, and backs up
every save before it touches one.

<details>
<summary><b>The manual way</b></summary>

1. Download the `...-<version>-all-in-one.zip` from the [latest release](../../releases/latest). Future releases too
   big for one zip come in parts (`...-all-in-one.part1.zip`, `.part2.zip`...): download them all.
2. Open the game's mod folder:
   - Ryujinx: right-click MHGU > *Open Mods Directory*
   - yuzu / Eden: right-click MHGU > *Open Mod Data Location*
3. Updating? Delete the old `MHGU Definitive Edition` folder first: files left over from an older release break the
   new one.
4. Extract the zip there (or each part, one after the other). You get one `MHGU Definitive Edition` folder.

</details>

> [!WARNING]
> - **Unequip the mod's armor and weapons before you remove the mod**, or the game crashes.
> - **Online:** everyone in the lobby needs the same release.

Running other mods too? [COMPATIBILITY.md](COMPATIBILITY.md) lists what clashes and what is known to work.

## Discord

The [Discord server](https://discord.gg/9J4H4x8Fzc) is where the mod lives between releases:

- **News:** announcements, the FAQ, the install guide and the monster list
- **Help:** #install-help when you're stuck, #bug-reports when something breaks
- **Hunting:** #hunt-lfg to find a party, voice channels to hunt together, #clips-showcase for your best hunts (and
  your funniest carts)
- **Ideas:** #monster-requests for the monster you want next
- **Et pour mes Français :** un salon rien que pour vous mes chéris

## Monsters

<table>
<tr>
<td align="center"><img src=".github/icons/Gogmazios.png" width="72" alt=""><br>Gogmazios</td>
<td align="center"><img src=".github/icons/Dalamadur.png" width="72" alt=""><br>Dalamadur</td>
<td align="center"><img src=".github/icons/Shah_Dalamadur.png" width="72" alt=""><br>Shah Dalamadur</td>
<td align="center"><img src=".github/icons/Tigerstripe_Zamtrios.png" width="72" alt=""><br>Tigerstripe Zamtrios</td>
<td align="center"><img src=".github/icons/Stygian_Zinogre.png" width="72" alt=""><br>Stygian Zinogre</td>
</tr>
<tr>
<td align="center"><img src=".github/icons/Black_Gravios.png" width="72" alt=""><br>Black Gravios</td>
<td align="center"><img src=".github/icons/Monoblos.png" width="72" alt=""><br>Monoblos</td>
<td align="center"><img src=".github/icons/Tidal_Najarala.png" width="72" alt=""><br>Tidal Najarala</td>
<td align="center"><img src=".github/icons/Shrouded_Nerscylla.png" width="72" alt=""><br>Shrouded Nerscylla</td>
<td align="center"><img src=".github/icons/Desert_Seltas_Queen.png" width="72" alt=""><br>Desert Seltas Queen</td>
</tr>
<tr>
<td align="center"><img src=".github/icons/Desert_Seltas.png" width="72" alt=""><br>Desert Seltas</td>
<td align="center"><img src=".github/icons/Crimson_Fatalis.png" width="72" alt=""><br>Crimson Fatalis (4U)</td>
<td align="center"><img src=".github/icons/Black_Diablos.png" width="72" alt=""><br>Black Diablos</td>
<td align="center"><img src=".github/icons/Blue_Yian_Kut-Ku.png" width="72" alt=""><br>Blue Yian Kut-Ku</td>
<td align="center"><img src=".github/icons/Red_Khezu.png" width="72" alt=""><br>Red Khezu</td>
</tr>
<tr>
<td align="center"><img src=".github/icons/Purple_Gypceros.png" width="72" alt=""><br>Purple Gypceros</td>
<td align="center"><img src=".github/icons/Pink_Rathian.png" width="72" alt=""><br>Pink Rathian</td>
<td align="center"><img src=".github/icons/Azure_Rathalos.png" width="72" alt=""><br>Azure Rathalos</td>
<td align="center"><img src=".github/icons/Frenzy.png" width="72" alt=""><br>Frenzied monsters</td>
<td align="center"><img src=".github/icons/Apex.png" width="72" alt=""><br>Apex monsters</td>
</tr>
</table>

## Coming next

Planned, in no particular order (and highly subject to change):

- Magnet Spike (a whole new weapon class, from MHF-ZZ)
- White Monoblos
- Ruby Basarios
- Emerald Congalala
- Ash Kecha Wacha
- Berserk Tetsucabra
- Plum Daimyo Hermitaur
- Oroshi Kirin
- Rusted Kushala Daora
- Dah'ren Mohran

Not planned, but very welcome as contributions:

- Jhen Mohran (MH3U)
- Dire Miralis (MH3U)

Want to port one, planned or not? Open an issue before you start, so two hunters don't end up carving the same
monster. Rather hunt it than port it? Ask for it in #monster-requests on the [Discord](https://discord.gg/9J4H4x8Fzc).

## Contributing

- **Found a bug?** Open an [issue](../../issues) with your release, what happened and your log.
- **Fix something or port a monster:** [CONTRIBUTING.md](CONTRIBUTING.md) (setup, workflow, rules), then
  [notes/porting-guide.md](notes/porting-guide.md) for a port. [ARCHITECTURE.md](ARCHITECTURE.md) maps the repo and
  how the mod works.
- **Work on the installer:** Rust only, no game files: [installer/README.md](installer/README.md).

The build runs on **Linux and Windows**. It needs Python 3.11+, LLVM (clang, lld), ffmpeg, opus and about 30 GB of
disk space; `tools/doctor.py` checks your machine and tells you what is missing.

## Credits

- [@Rukasu1609](https://github.com/Rukasu1609): 12 monster ports, from Black Gravios to Azure Rathalos
- [@jM5557](https://github.com/jM5557): support for yuzu, Eden and other yuzu-based emulators
- [Jeremiah V10](https://fanonmonsterhunter.fandom.com/wiki/User:Jeremiah_V10): the Crimson Fatalis icon

Full details in [CREDITS.md](CREDITS.md).

## License

GNU General Public License v3.0 or later (GPL-3.0-or-later): you can redistribute and modify this project under version 3 of the License or, at your option, any later version. See [LICENSE](LICENSE). Game data and assets stay their owners' and are not covered by this license.
